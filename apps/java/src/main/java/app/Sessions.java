package app;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * The memory-heavy app: a session store (apps/README.md).
 * Each request saves a new session of `size_kib` KiB and reads `reads` saved ones picked at random. A session expires
 * `ttl_s` seconds after it was saved. So the data in use is about request rate x ttl_s x size_kib: it follows the load
 * of the last ttl_s seconds. Little CPU per request.
 * Session number n always holds the same bytes, so its check value is the same in every language.
 */
final class Sessions {
    static final int STRIDE = 64;   // a read touches one byte in every 64, one per cache line

    private record Session(long expires, byte[] data) {}

    private final int size, reads;
    private final long ttlNanos;
    private final HashMap<Long, Session> store = new HashMap<>();   // guarded by this
    private final SplitMix64 picks = new SplitMix64(4);              // guarded by this
    private long oldest, nextId;                                     // guarded by this

    Sessions(int sizeKib, int ttlSeconds, int reads) {
        this.size = sizeKib * 1024;
        this.ttlNanos = ttlSeconds * 1_000_000_000L;
        this.reads = reads;
    }

    /** One request. Saving runs under one lock (a few microseconds); the reads don't. */
    Map<String, Object> answer() {
        long id, live;
        byte[] data;
        long[] wanted = new long[reads];
        Session[] found = new Session[reads];
        synchronized (this) {
            long now = System.nanoTime();
            while (oldest < nextId && store.get(oldest).expires <= now) store.remove(oldest++);
            id = nextId++;
            data = content(id, size);
            store.put(id, new Session(now + ttlNanos, data));
            live = nextId - oldest;
            for (int i = 0; i < reads; i++) {
                wanted[i] = oldest + Long.remainderUnsigned(picks.next(), live);
                found[i] = store.get(wanted[i]);
            }
        }
        long read = 0;
        for (Session s : found) read += check(s.data);
        var body = new LinkedHashMap<String, Object>();
        body.put("id", id);
        body.put("live", live);
        body.put("check", check(data));
        body.put("read", read);
        return body;
    }

    /** The bytes of session number id: one 8-byte number, written again and again (so every page is really used). */
    static byte[] content(long id, int size) {
        long p = new SplitMix64(id).next();
        byte[] data = new byte[size];
        for (int i = 0; i < size; i += 8)
            for (int b = 0; b < 8; b++) data[i + b] = (byte) (p >>> (8 * b));
        return data;
    }

    /** Reads one byte in every 64 and adds them up. */
    static long check(byte[] data) {
        long sum = 0;
        for (int i = 0; i < data.length; i += STRIDE) sum += data[i] & 0xFF;
        return sum;
    }
}

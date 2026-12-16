import com.sun.net.httpserver.HttpServer;
import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.net.InetSocketAddress;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReferenceArray;

/**
 * Small web app to see what SoftMaxHeapSize does under load. Not one of the study's test apps.
 * It keeps a cache of many small objects alive. Every request builds and reads a pile of short-lived objects (garbage
 * afterwards) and replaces a few cache entries, so the collector has both young and old garbage to deal with.
 * Prints one CSV row per second.
 * Usage: java App <cache MiB> <garbage KiB per request> <how often each request reads its garbage: more = more CPU>
 */
public class App {
    record Entry(long key, byte[] value) {}

    static final int VALUE = 1024;                 // bytes in one small object
    static final int REPLACED = 16;                // cache entries replaced by each request
    static final long MIB = 1024 * 1024;
    static final AtomicLong requests = new AtomicLong();
    static volatile long peakUsed;

    public static void main(String[] args) throws Exception {
        int entries = Integer.parseInt(args[0]) * 1024, garbageKib = Integer.parseInt(args[1]), passes = Integer.parseInt(args[2]);
        var cache = new AtomicReferenceArray<Entry>(entries);
        for (int i = 0; i < entries; i++) cache.set(i, new Entry(i, new byte[VALUE]));

        var server = HttpServer.create(new InetSocketAddress(8080), 1024);
        server.setExecutor(Executors.newFixedThreadPool(64));
        server.createContext("/", exchange -> {
            byte[] body = Long.toString(work(cache, garbageKib, passes)).getBytes();
            requests.incrementAndGet();
            exchange.sendResponseHeaders(200, body.length);
            try (var out = exchange.getResponseBody()) { out.write(body); }
        });
        server.start();

        Thread peak = new Thread(App::watchPeak, "peak");
        peak.setDaemon(true);
        peak.start();
        printRows();
    }

    /** One request: fill garbageKib small arrays, read them (passes times) and some cache entries back, replace a few entries. */
    static long work(AtomicReferenceArray<Entry> cache, int garbageKib, int passes) {
        var random = ThreadLocalRandom.current();
        byte[][] pile = new byte[garbageKib][];
        for (int i = 0; i < pile.length; i++) {
            pile[i] = new byte[VALUE];
            pile[i][i % VALUE] = (byte) i;
        }
        long sum = 0;
        for (int pass = 0; pass < passes; pass++)
            for (byte[] b : pile)
                for (int i = 0; i < VALUE; i += 4) sum = sum * 31 + b[i];
        for (int i = 0; i < REPLACED; i++) {
            int slot = random.nextInt(cache.length());
            sum += cache.get(slot).key();
            cache.set(slot, new Entry(slot, pile[i]));
        }
        return sum;
    }

    static void watchPeak() {
        Runtime rt = Runtime.getRuntime();
        while (true) {
            peakUsed = Math.max(peakUsed, rt.totalMemory() - rt.freeMemory());
            java.util.concurrent.locks.LockSupport.parkNanos(10_000_000);
        }
    }

    static void printRows() throws InterruptedException {
        Runtime rt = Runtime.getRuntime();
        System.out.println("time,cpus,heap_peak_mib,heap_committed_mib,gc_cycles,requests");
        while (true) {
            Thread.sleep(1000 - System.currentTimeMillis() % 1000);
            long cycles = 0;
            for (GarbageCollectorMXBean gc : ManagementFactory.getGarbageCollectorMXBeans())
                if (gc.getName().endsWith("Cycles")) cycles += gc.getCollectionCount();
            long peak = peakUsed;
            peakUsed = 0;
            System.out.printf("%d,%d,%d,%d,%d,%d%n", System.currentTimeMillis() / 1000, rt.availableProcessors(),
                peak / MIB, rt.totalMemory() / MIB, cycles, requests.get());
        }
    }
}

package app;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The held-out mixed app: a product search with a result cache (apps/README.md, D-005, D-022). Only for the final
 * evaluation: no data, tuning or feature choices are taken from it.
 * At start it makes a catalogue of `items` products, each a title of `words` words, and a weight for every word (how
 * rare it is across the catalogue). Each request searches for one of `queries` possible searches, popular ones much more
 * often. An answer still in the cache costs almost nothing. Otherwise the app scans the whole catalogue (CPU), keeps the
 * 10 best products and stores the answer, with a page of `result_kib` KiB, for `ttl_s` seconds (memory). More load fills
 * the cache (more memory) and makes hits more likely (less CPU per request): CPU and memory move together.
 */
final class Search {
    static final int TOP = 10;

    private record Entry(long expires, List<List<Object>> top, byte[] page) {}

    private final String[] vocab;
    private final String[][] items;
    private final HashMap<String, Double> weight = new HashMap<>();
    private final int queries, pageSize;
    private final long ttlNanos;
    // insertion order is expiry order: an entry is stored once, when its search missed, and removed when it expires
    private final LinkedHashMap<Integer, Entry> cache = new LinkedHashMap<>();   // guarded by this
    private final SplitMix64 picks = new SplitMix64(14);                            // guarded by this

    Search(int itemCount, int words, int vocabSize, int queries, int resultKib, int ttlSeconds) {
        this.queries = queries;
        this.pageSize = resultKib * 1024;
        this.ttlNanos = ttlSeconds * 1_000_000_000L;
        // The vocabulary: words of 3 to 10 letters
        var letters = new SplitMix64(11);
        vocab = new String[vocabSize];
        for (int i = 0; i < vocabSize; i++) {
            char[] w = new char[3 + letters.below(8)];
            for (int j = 0; j < w.length; j++) w[j] = (char) ('a' + letters.below(26));
            vocab[i] = new String(w);
        }
        // The catalogue; the smaller of two draws makes some words much more common than others
        var titles = new SplitMix64(12);
        items = new String[itemCount][words];
        for (String[] item : items)
            for (int k = 0; k < words; k++) item[k] = vocab[Math.min(titles.below(vocabSize), titles.below(vocabSize))];
        // Weight of a word = products / (1 + products whose title has it): rare words weigh more
        var containing = new HashMap<String, Integer>();
        for (String[] item : items)
            for (String w : new HashSet<>(Arrays.asList(item))) containing.merge(w, 1, Integer::sum);
        containing.forEach((w, n) -> weight.put(w, (double) itemCount / (1 + n)));
    }

    /** One request: the given search, or the next one in turn. */
    Map<String, Object> answer(Integer query) {
        int q;
        Entry e;
        synchronized (this) {
            long now = System.nanoTime();
            var oldest = cache.values().iterator();
            while (oldest.hasNext() && oldest.next().expires <= now) oldest.remove();
            q = query != null ? query : Math.min(picks.below(queries), picks.below(queries));
            e = cache.get(q);
        }
        boolean hit = e != null;
        String[] words = words(q);
        int cached;
        if (hit) {
            synchronized (this) {
                cached = cache.size();
            }
        } else {
            var top = best(words);              // the scan runs outside the lock, so requests use all CPUs
            byte[] page = Sessions.content(q, pageSize);
            synchronized (this) {
                e = cache.get(q);               // another request may have stored the same search meanwhile
                if (e == null) {
                    e = new Entry(System.nanoTime() + ttlNanos, top, page);
                    cache.put(q, e);
                }
                cached = cache.size();
            }
        }
        var body = new LinkedHashMap<String, Object>();
        body.put("query", q);
        body.put("words", Arrays.asList(words));
        body.put("hit", hit);
        body.put("top", e.top);
        body.put("cached", cached);
        body.put("check", Sessions.check(e.page));
        return body;
    }

    /** The 2 or 3 words of search number q. */
    String[] words(int q) {
        var g = new SplitMix64(q);
        String[] w = new String[2 + g.below(2)];
        for (int i = 0; i < w.length; i++) w[i] = vocab[Math.min(g.below(vocab.length), g.below(vocab.length))];
        return w;
    }

    /** Scans the whole catalogue: a product's score is the weight of every title word that is searched for, added up
     * in title order. The 10 best, ties by product number. */
    private List<List<Object>> best(String[] words) {
        Set<String> wanted = new HashSet<>(Arrays.asList(words));
        var found = new ArrayList<double[]>();
        for (int i = 0; i < items.length; i++) {
            double score = 0;
            for (String w : items[i]) if (wanted.contains(w)) score += weight.get(w);
            if (score > 0) found.add(new double[] {i, score});
        }
        found.sort((a, b) -> a[1] != b[1] ? Double.compare(b[1], a[1]) : Double.compare(a[0], b[0]));
        List<List<Object>> top = new ArrayList<>(TOP);
        for (double[] f : found.subList(0, Math.min(TOP, found.size()))) top.add(List.of((int) f[0], f[1]));
        return top;
    }

    int queries() {
        return queries;
    }
}

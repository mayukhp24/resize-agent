package app;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicLong;

/**
 * The CPU-heavy app: a keyword finder (apps/README.md).
 * At start it makes `docs` documents of `words` words each and a weight for every word (how rare it is across the
 * documents). They stay in memory the whole run: the app's steady data in use. Each request takes the next document,
 * splits it into words, counts them, scores each word as count x weight, and answers with the 10 best.
 * More words per document = more CPU and more garbage per request.
 */
final class Keywords {
    static final int STREAM = 200_000;   // words in the text that every document is cut from
    static final int TOP = 10;
    static final Comparator<Map.Entry<String, Double>> BEST_FIRST =
        Map.Entry.<String, Double>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey());

    private final String[] docs;
    private final HashMap<String, Double> weight = new HashMap<>();
    private final AtomicLong next = new AtomicLong();

    Keywords(int docCount, int words, int vocabSize) {
        if (words > STREAM) throw new IllegalArgumentException("words must be at most " + STREAM);
        // The vocabulary: words of 3 to 10 letters
        var letters = new SplitMix64(1);
        String[] vocab = new String[vocabSize];
        for (int i = 0; i < vocabSize; i++) {
            char[] w = new char[3 + letters.below(8)];
            for (int j = 0; j < w.length; j++) w[j] = (char) ('a' + letters.below(26));
            vocab[i] = new String(w);
        }
        // One long text; the smaller of two draws makes some words much more common than others, as in real text
        var text = new SplitMix64(2);
        String[] stream = new String[STREAM];
        for (int i = 0; i < STREAM; i++) stream[i] = vocab[Math.min(text.below(vocabSize), text.below(vocabSize))];
        // Each document is `words` words of that text from a random start, wrapping round at the end
        var starts = new SplitMix64(3);
        docs = new String[docCount];
        for (int d = 0; d < docCount; d++) {
            int start = starts.below(STREAM);
            var doc = new StringBuilder();
            for (int k = 0; k < words; k++) {
                if (k > 0) doc.append(' ');
                doc.append(stream[(start + k) % STREAM]);
            }
            docs[d] = doc.toString();
        }
        // Weight of a word = documents / (1 + documents that contain it): rare words weigh more
        var containing = new HashMap<String, Integer>();
        for (String doc : docs)
            for (String w : new HashSet<>(Arrays.asList(doc.split(" ")))) containing.merge(w, 1, Integer::sum);
        containing.forEach((w, n) -> weight.put(w, (double) docCount / (1 + n)));
    }

    /** One request: the given document, or the next one in turn. */
    Map<String, Object> answer(Integer doc) {
        int d = doc != null ? doc : (int) Long.remainderUnsigned(next.getAndIncrement(), docs.length);
        String[] words = docs[d].split(" ");
        var counts = new HashMap<String, Integer>();
        for (String w : words) counts.merge(w, 1, Integer::sum);
        var scored = new ArrayList<Map.Entry<String, Double>>(counts.size());
        counts.forEach((w, n) -> scored.add(Map.entry(w, n * weight.get(w))));
        scored.sort(BEST_FIRST);
        List<List<Object>> top = new ArrayList<>(TOP);
        for (var e : scored.subList(0, Math.min(TOP, scored.size()))) top.add(List.of(e.getKey(), e.getValue()));
        var body = new LinkedHashMap<String, Object>();
        body.put("doc", d);
        body.put("words", words.length);
        body.put("unique", counts.size());
        body.put("top", top);
        return body;
    }

    int documents() {
        return docs.length;
    }
}

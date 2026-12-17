package app;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/**
 * The app's settings, from the environment variable APP_ARGS: "app=keywords docs=1000 words=10000 vocab=50000" or
 * "app=sessions size_kib=16 ttl_s=60 reads=4". Every setting has to be given (D-011: nothing left to defaults), and an
 * unknown one stops the app, so a typo can't go unnoticed. The same rules in all three languages.
 */
final class Settings {
    static final Map<String, Set<String>> KEYS = Map.of(
        "keywords", Set.of("docs", "words", "vocab"),
        "sessions", Set.of("size_kib", "ttl_s", "reads"));

    final String app;
    private final Map<String, String> values = new LinkedHashMap<>();

    Settings(String text) {
        if (text == null || text.isBlank()) throw new IllegalArgumentException("APP_ARGS is empty");
        for (String pair : text.trim().split("\\s+")) {
            int eq = pair.indexOf('=');
            if (eq <= 0) throw new IllegalArgumentException("APP_ARGS: '" + pair + "' is not key=value");
            values.put(pair.substring(0, eq), pair.substring(eq + 1));
        }
        app = values.remove("app");
        if (!KEYS.containsKey(app)) throw new IllegalArgumentException("APP_ARGS: app must be keywords or sessions, not " + app);
        if (!values.keySet().equals(KEYS.get(app)))
            throw new IllegalArgumentException("APP_ARGS: " + app + " needs exactly " + KEYS.get(app) + ", got " + values.keySet());
    }

    int integer(String key) {
        int n = Integer.parseInt(values.get(key));
        if (n <= 0) throw new IllegalArgumentException("APP_ARGS: " + key + " must be above 0");
        return n;
    }

    @Override
    public String toString() {
        return "app=" + app + " " + values;
    }
}

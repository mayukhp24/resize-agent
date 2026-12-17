package app;

import java.util.Map;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/**
 * The study's Java test apps (apps/README.md), on Spring Boot (Spring MVC, Tomcat). APP_ARGS picks the app and its
 * settings; only that app is built and answers.
 *   GET /keywords[?doc=N]   the CPU-heavy app
 *   GET /sessions           the memory-heavy app
 *   GET /search[?q=N]       the held-out mixed app (final evaluation only, D-005)
 *   GET /                   "ok"
 * Run it as process 1 (exec java ... -jar app.jar), so the run driver can reach it with jcmd 1.
 */
@SpringBootApplication
public class TestApp {
    static final Settings SETTINGS = new Settings(System.getenv("APP_ARGS"));

    public static void main(String[] args) {
        System.out.println("settings: " + SETTINGS);
        SpringApplication.run(TestApp.class, args);
        Rows.start();
    }

    @RestController
    static class Endpoints {
        private final Keywords keywords;
        private final Sessions sessions;
        private final Search search;

        Endpoints() {
            Settings s = SETTINGS;
            long start = System.nanoTime();
            keywords = s.app.equals("keywords") ? new Keywords(s.integer("docs"), s.integer("words"), s.integer("vocab")) : null;
            sessions = s.app.equals("sessions") ? new Sessions(s.integer("size_kib"), s.integer("ttl_s"), s.integer("reads")) : null;
            search = s.app.equals("search") ? new Search(s.integer("items"), s.integer("words"), s.integer("vocab"),
                s.integer("queries"), s.integer("result_kib"), s.integer("ttl_s")) : null;
            System.out.printf("%s ready in %.1f s%n", s.app, (System.nanoTime() - start) / 1e9);
        }

        @GetMapping("/")
        String ok() {
            return "ok";
        }

        @GetMapping("/keywords")
        Map<String, Object> keywords(@RequestParam(required = false) Integer doc) {
            if (keywords == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "this pod runs " + SETTINGS.app);
            if (doc != null && (doc < 0 || doc >= keywords.documents()))
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "doc must be 0 to " + (keywords.documents() - 1));
            var body = keywords.answer(doc);
            Rows.requests.incrementAndGet();
            return body;
        }

        @GetMapping("/sessions")
        Map<String, Object> sessions() {
            if (sessions == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "this pod runs " + SETTINGS.app);
            var body = sessions.answer();
            Rows.requests.incrementAndGet();
            return body;
        }

        @GetMapping("/search")
        Map<String, Object> search(@RequestParam(required = false) Integer q) {
            if (search == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "this pod runs " + SETTINGS.app);
            if (q != null && (q < 0 || q >= search.queries()))
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "q must be 0 to " + (search.queries() - 1));
            var body = search.answer(q);
            Rows.requests.incrementAndGet();
            return body;
        }
    }
}

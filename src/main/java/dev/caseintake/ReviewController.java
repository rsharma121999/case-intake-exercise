package dev.caseintake;

import com.fasterxml.jackson.databind.JsonNode;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.stream.Stream;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = {"http://localhost:5173", "http://127.0.0.1:5173"})
public class ReviewController {
    private final Path root = Path.of(System.getProperty("caseintake.root", ".")).toAbsolutePath();
    private final JsonNode catalog;

    public ReviewController(com.fasterxml.jackson.databind.ObjectMapper mapper) throws IOException {
        catalog = mapper.readTree(root.resolve("catalog/field_catalog.json").toFile());
    }

    @GetMapping("/catalog")
    public JsonNode catalog() { return catalog; }

    @GetMapping("/documents")
    public List<Map<String, Object>> documents() throws IOException {
        try (Stream<Path> files = Files.list(root.resolve("documents"))) {
            return files.filter(p -> p.getFileName().toString().matches("D\\d{2}\\.txt"))
                    .sorted().map(p -> {
                        String id = p.getFileName().toString().replace(".txt", "");
                        try {
                            JsonNode output = json(root.resolve("out/" + id + ".json"));
                            String text = Files.readString(p);
                            String title = text.lines().filter(line -> !line.isBlank()).findFirst().orElse(id);
                            return Map.<String,Object>of("id", id, "title", title,
                                    "cases", output.path("cases").size(), "flags", output.path("flags"));
                        } catch (IOException e) { throw new IllegalStateException(e); }
                    }).toList();
        }
    }

    @GetMapping("/documents/{id}")
    public Map<String, Object> document(@PathVariable String id) throws IOException {
        if (!id.matches("D\\d{2}")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
        Path textFile = root.resolve("documents/" + id + ".txt");
        Path outputFile = root.resolve("out/" + id + ".json");
        if (!Files.exists(textFile) || !Files.exists(outputFile)) throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        return Map.of("id", id, "text", Files.readString(textFile), "output", json(outputFile));
    }

    private JsonNode json(Path path) throws IOException {
        return new com.fasterxml.jackson.databind.ObjectMapper().readTree(path.toFile());
    }
}

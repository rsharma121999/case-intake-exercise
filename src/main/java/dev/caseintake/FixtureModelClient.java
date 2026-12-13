package dev.caseintake;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.stereotype.Component;

import java.nio.file.Path;

@Component
public class FixtureModelClient implements ModelClient {
    private final ObjectMapper mapper;
    private final Path root = Path.of(System.getProperty("caseintake.root", ".")).toAbsolutePath();
    public FixtureModelClient(ObjectMapper mapper) { this.mapper = mapper; }

    @Override public JsonNode extract(String documentId, String documentText, JsonNode catalog) throws Exception {
        JsonNode fixture = mapper.readTree(root.resolve("fixtures/" + documentId + ".json").toFile());
        return fixture.path("response").deepCopy();
    }
}

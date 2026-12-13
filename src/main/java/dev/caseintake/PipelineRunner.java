package dev.caseintake;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

import java.nio.file.*;
import java.time.LocalDate;
import java.util.*;
import java.util.regex.Pattern;

@Component
public class PipelineRunner implements CommandLineRunner {
    private final ObjectMapper mapper;
    private final GeminiModelClient gemini;
    private final FixtureModelClient fixtures;
    private final Path root = Path.of(System.getProperty("caseintake.root", ".")).toAbsolutePath();
    @Value("${pipeline.run:false}") boolean run;
    @Value("${pipeline.mode:replay}") String mode;
    @Value("${pipeline.catalog:catalog/field_catalog.json}") String catalogPath;

    public PipelineRunner(ObjectMapper mapper, GeminiModelClient gemini, FixtureModelClient fixtures) {
        this.mapper = mapper; this.gemini = gemini; this.fixtures = fixtures;
    }

    @Override public void run(String... args) throws Exception {
        if (!run) return;
        JsonNode catalog = mapper.readTree(root.resolve(catalogPath).toFile());
        try (var docs = Files.list(root.resolve("documents"))) {
            for (Path source : docs.filter(p -> p.getFileName().toString().matches("D\\d{2}\\.txt")).sorted().toList()) {
                String id = source.getFileName().toString().replace(".txt", "");
                JsonNode extracted = (mode.equals("replay") ? fixtures : gemini).extract(id, Files.readString(source), catalog);
                writeValidated(id, extracted, catalog);
            }
        }
    }

    private void writeValidated(String id, JsonNode response, JsonNode catalog) throws Exception {
        ObjectNode output = response.deepCopy();
        output.put("document_id", id);
        output.put("catalog_version", catalog.path("catalog_version").asText());
        Map<String, JsonNode> fields = new LinkedHashMap<>();
        catalog.path("fields").forEach(field -> fields.put(field.path("id").asText(), field));
        String text = Files.readString(root.resolve("documents/" + id + ".txt"));
        for (JsonNode oneCase : output.path("cases")) {
            JsonNode rawFields = oneCase.path("fields");
            ObjectNode caseFields = mapper.createObjectNode();
            if (rawFields.isObject()) {
                rawFields.fields().forEachRemaining(entry -> caseFields.set(entry.getKey(), entry.getValue()));
            } else if (rawFields.isArray()) {
                rawFields.forEach(field -> {
                    String idFromField = field.path("id").asText();
                    if (!idFromField.isBlank()) caseFields.set(idFromField, field);
                });
            }
            ObjectNode complete = mapper.createObjectNode();
            for (var entry : fields.entrySet()) {
                JsonNode field = caseFields.path(entry.getKey());
                complete.set(entry.getKey(), normalize(field, entry.getValue(), text));
            }
            ((ObjectNode) oneCase).set("fields", complete);
        }
        Files.createDirectories(root.resolve("out"));
        mapper.writerWithDefaultPrettyPrinter().writeValue(root.resolve("out/" + id + ".json").toFile(), output);
    }

    private JsonNode normalize(JsonNode source, JsonNode definition, String text) {
        if (source == null || source.isMissingNode()) return unknown("No recorded value for this catalog field.");
        String status = source.path("status").asText("unknown");
        if (status.equals("unknown") || status.equals("conflict")) {
            ObjectNode unresolved=mapper.createObjectNode(); unresolved.put("status",status);
            unresolved.set("note", source.has("note") ? source.path("note") : mapper.getNodeFactory().textNode("No value could be determined."));
            return unresolved;
        }
        if (!status.equals("extracted") || !source.has("value")) return unknown("Invalid model status.");
        JsonNode value = source.path("value");
        String invalid = validate(value, definition);
        ArrayNode provenance = mapper.createArrayNode();
        for (JsonNode item : source.path("provenance")) {
            String quote = item.path("quote").asText();
            if (quote.isBlank()) continue;
            int start = text.indexOf(quote);
            if (start < 0) continue;
            if (quote.codePointCount(0, quote.length()) < 3) {
                int contextStart = Math.max(0, start - 12);
                while (contextStart > 0 && !Character.isWhitespace(text.charAt(contextStart - 1))) contextStart--;
                int contextEnd = Math.min(text.length(), start + quote.length() + 12);
                while (contextEnd < text.length() && !Character.isWhitespace(text.charAt(contextEnd))) contextEnd++;
                String expanded = text.substring(contextStart, contextEnd).trim();
                if (expanded.codePointCount(0, expanded.length()) >= 3) {
                    quote = expanded;
                    start = text.indexOf(quote);
                }
            }
            ObjectNode span = mapper.createObjectNode(); span.put("quote", quote);
            span.put("start", text.codePointCount(0, start));
            span.put("end", text.codePointCount(0, start + quote.length()));
            provenance.add(span);
        }
        if (!invalid.isEmpty() || provenance.isEmpty()) return unknown(invalid.isEmpty() ? "Citation was not found in source text." : invalid);
        ObjectNode result = mapper.createObjectNode(); result.put("status", "extracted"); result.set("value", value);
        result.put("confidence", source.path("confidence").asText("low")); result.set("provenance", provenance);
        if (source.has("note")) result.set("note", source.path("note"));
        return result;
    }

    private ObjectNode unknown(String note) { ObjectNode out=mapper.createObjectNode(); out.put("status","unknown"); out.put("note",note); return out; }

    private String validate(JsonNode value, JsonNode field) {
        String type = field.path("type").asText(); JsonNode validation = field.path("validation");
        if (type.equals("coded") || type.equals("coded_multi")) {
            Set<String> codes=new HashSet<>(); field.path("options").forEach(o->codes.add(o.path("code").asText()));
            if (type.equals("coded")) return codes.contains(value.asText()) ? "" : "Value is outside the catalog options.";
            if (!value.isArray()) return "Expected an array of catalog options.";
            for (JsonNode item:value) if (!codes.contains(item.asText())) return "Value is outside the catalog options.";
            if (value.size()>1 && value.toString().contains("\"none\"")) return "none must be the only seriousness option.";
        }
        if (type.equals("date")) {
            try { LocalDate.parse(value.asText()); }
            catch (RuntimeException e) { return "Expected a valid ISO date."; }
        }
        if (type.equals("integer") && !value.isIntegralNumber()) return "Expected an integer.";
        if (type.equals("number") && !value.isNumber()) return "Expected a number.";
        if (type.equals("string") && !value.isTextual()) return "Expected a string.";
        if (type.equals("string_list") && (!value.isArray() || !allText(value))) return "Expected a list of strings.";
        if ((type.equals("integer") || type.equals("number")) && validation.has("min") && value.asDouble() < validation.path("min").asDouble()) return "Value is below the catalog minimum.";
        if ((type.equals("integer") || type.equals("number")) && validation.has("max") && value.asDouble() > validation.path("max").asDouble()) return "Value is above the catalog maximum.";
        if (validation.has("pattern") && !Pattern.matches(validation.path("pattern").asText(), value.asText())) return "Value does not match the catalog pattern.";
        return "";
    }

    private boolean allText(JsonNode value) {
        for (JsonNode item : value) if (!item.isTextual()) return false;
        return true;
    }
}

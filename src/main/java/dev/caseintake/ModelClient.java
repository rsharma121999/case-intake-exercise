package dev.caseintake;

import com.fasterxml.jackson.databind.JsonNode;

public interface ModelClient {
    JsonNode extract(String documentId, String documentText, JsonNode catalog) throws Exception;
}

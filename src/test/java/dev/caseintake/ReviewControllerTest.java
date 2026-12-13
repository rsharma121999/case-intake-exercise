package dev.caseintake;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
import static org.hamcrest.Matchers.greaterThan;

@SpringBootTest(properties = "caseintake.root=.")
@AutoConfigureMockMvc
class ReviewControllerTest {
    @Autowired MockMvc mvc;
    @Test void servesCatalogAndDocumentList() throws Exception {
        mvc.perform(get("/api/catalog")).andExpect(status().isOk()).andExpect(jsonPath("$.fields.length()", greaterThan(0)));
        mvc.perform(get("/api/documents")).andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value("D01"));
    }

    @Test void servesDocumentSourceAndFixtureOutput() throws Exception {
        mvc.perform(get("/api/documents/D01")).andExpect(status().isOk())
                .andExpect(jsonPath("$.text").value(org.hamcrest.Matchers.containsString("Mrs M.K.")))
                .andExpect(jsonPath("$.output.document_id").value("D01"));
    }
}

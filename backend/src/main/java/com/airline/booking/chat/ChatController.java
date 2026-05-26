package com.airline.booking.chat;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.Map;

/**
 * Thin proxy that forwards chat turns from the React UI to the Python agent
 * service (root agent). Keeps the browser from talking to the agent service
 * directly so all traffic flows through a single trusted backend.
 */
@RestController
@RequestMapping("/api/chat")
@CrossOrigin(origins = "*")
public class ChatController {

    private final WebClient client;

    public ChatController(@Value("${agent.service.url}") String agentUrl) {
        this.client = WebClient.builder().baseUrl(agentUrl).build();
    }

    @PostMapping
    public Mono<Map> chat(@RequestBody Map<String, Object> body) {
        return client.post()
                .uri("/agent/chat")
                .bodyValue(body)
                .retrieve()
                .bodyToMono(Map.class);
    }
}

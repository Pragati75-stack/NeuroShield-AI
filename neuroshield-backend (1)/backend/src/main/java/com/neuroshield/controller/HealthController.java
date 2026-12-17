package com.neuroshield.controller;

import com.neuroshield.dto.HealthResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/health")
public class HealthController {

    @GetMapping
    public HealthResponse health() {

        return new HealthResponse("NeuroShield AI", "UP", "Backend is running");
    }
}

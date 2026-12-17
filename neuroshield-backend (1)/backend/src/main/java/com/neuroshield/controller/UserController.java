
package com.neuroshield.controller;

import com.neuroshield.entity.User;
import com.neuroshield.service.UserService;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/users")
public class UserController {

    private final UserService userService;

    public UserController(UserService userService) {
        this.userService = userService;
    }

    // Signup API
    @PostMapping("/signup")
    public ResponseEntity<UserResponse> signup(
            @Valid @RequestBody SignupRequest request) {

        User user = userService.signup(
                request.fullName(),
                request.email(),
                request.password()
        );

        return ResponseEntity.status(HttpStatus.CREATED)
                .body(UserResponse.from(user));
    }

    // Login API
    @PostMapping("/login")
    public ResponseEntity<UserResponse> login(
            @Valid @RequestBody LoginRequest request) {

        User user = userService.login(
                request.email(),
                request.password()
        );

        return ResponseEntity.ok(UserResponse.from(user));
    }

    // Signup request
    public record SignupRequest(
            @NotBlank
            @Size(max = 100)
            String fullName,

            @NotBlank
            @Email
            @Size(max = 150)
            String email,

            @NotBlank
            @Size(min = 8, max = 100)
            String password
    ) {}

    // Login request
    public record LoginRequest(
            @NotBlank
            @Email
            String email,

            @NotBlank
            String password
    ) {}

    // Safe response: never return password or password hash
    public record UserResponse(
            Long id,
            String fullName,
            String email,
            String accountStatus
    ) {
        public static UserResponse from(User user) {
            return new UserResponse(
                    user.getId(),
                    user.getFullName(),
                    user.getEmail(),
                    user.getAccountStatus()
            );
        }
    }
}


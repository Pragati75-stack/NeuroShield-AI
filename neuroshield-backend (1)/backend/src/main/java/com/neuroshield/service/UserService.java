
package com.neuroshield.service;

import com.neuroshield.entity.User;
import com.neuroshield.repository.UserRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Locale;

@Service
public class UserService {

    private final UserRepository userRepository;

    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    @Transactional
    public User signup(String fullName, String email, String password) {

        if (fullName == null || fullName.isBlank()) {
            throw new IllegalArgumentException("Full name is required");
        }

        if (email == null || email.isBlank()
                || !email.matches("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")) {
            throw new IllegalArgumentException("Please enter a valid email");
        }

        if (password == null || password.length() < 8) {
            throw new IllegalArgumentException(
                    "Password must contain at least 8 characters");
        }

        String normalizedEmail = email.trim().toLowerCase(Locale.ROOT);

        if (userRepository.existsByEmail(normalizedEmail)) {
            throw new IllegalArgumentException(
                    "An account with this email already exists");
        }

        User user = new User(
                fullName.trim(),
                normalizedEmail,
                password
        );

        // TEMPORARY: Plain-text password for local testing only.
        user.setPasswordHash(password);

        user.setAccountStatus("ACTIVE");

        return userRepository.save(user);
    }

    @Transactional(readOnly = true)
    public User login(String email, String password) {

        if (email == null || password == null) {
            throw new IllegalArgumentException(
                    "Email and password are required");
        }

        User user = userRepository.findByEmail(
                        email.trim().toLowerCase(Locale.ROOT))
                .orElseThrow(() -> new IllegalArgumentException(
                        "Invalid email or password"));

        if (!"ACTIVE".equals(user.getAccountStatus())) {
            throw new IllegalArgumentException("Account is inactive");
        }

        // TEMPORARY: Plain-text comparison for local testing only.
        if (!user.getPasswordHash().equals(password)) {
            throw new IllegalArgumentException("Invalid email or password");
        }

        return user;
    }
}

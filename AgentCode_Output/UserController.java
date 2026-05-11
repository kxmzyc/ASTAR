package com.refactored.user.controller;

import com.refactored.user.dto.CheckoutRequest;
import com.refactored.user.dto.CheckoutResponse;
import com.refactored.user.entity.User;
import com.refactored.user.service.UserService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;

/**
 * 用户REST控制器
 * 职责：接收HTTP请求、参数校验、委托Service处理、返回标准化响应
 */
@RestController
@RequestMapping("/api/v1/users")
@Validated
public class UserController {

    private static final Logger log = LoggerFactory.getLogger(UserController.class);

    private final UserService userService;

    public UserController(UserService userService) {
        this.userService = userService;
    }

    /**
     * 根据ID查询用户信息
     * GET /api/v1/users/{id}
     */
    @GetMapping("/{id}")
    public ResponseEntity<User> getUser(@PathVariable("id") Long id) {
        log.info("查询用户信息，id={}", id);
        User user = userService.getUserById(id);
        return ResponseEntity.ok(user);
    }

    /**
     * 用户结账
     * POST /api/v1/users/checkout
     * 替代遗留系统的processUserDataAndCheckout方法
     */
    @PostMapping("/checkout")
    public ResponseEntity<CheckoutResponse> checkout(@Valid @RequestBody CheckoutRequest request) {
        log.info("收到结账请求，userId={}, items={}", request.getUserId(), request.getItems());
        CheckoutResponse response = userService.checkout(request.getUserId(), request.getItems());
        if (response.isSuccess()) {
            return ResponseEntity.ok(response);
        } else {
            return ResponseEntity.badRequest().body(response);
        }
    }
}

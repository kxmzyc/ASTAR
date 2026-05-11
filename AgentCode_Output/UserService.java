package com.refactored.user.service;

import com.refactored.user.dto.CheckoutResponse;
import com.refactored.user.entity.User;
import com.refactored.user.exception.BusinessException;
import com.refactored.user.exception.UserNotFoundException;
import com.refactored.user.repository.UserRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.Optional;

/**
 * 用户业务逻辑层
 * 职责：用户查询、余额校验、结账扣款
 * 事务保证：通过@Transactional + 悲观锁防止并发竞态
 */
@Service
public class UserService {

    private static final Logger log = LoggerFactory.getLogger(UserService.class);

    private final UserRepository userRepository;
    private final OrderService orderService;

    public UserService(UserRepository userRepository, OrderService orderService) {
        this.userRepository = userRepository;
        this.orderService = orderService;
    }

    /**
     * 根据ID查询用户
     */
    public User getUserById(Long userId) {
        return userRepository.findById(userId)
                .orElseThrow(() -> new UserNotFoundException("用户不存在，ID: " + userId));
    }

    /**
     * 用户结账处理
     * 重构自遗留系统的processUserDataAndCheckout方法
     * 
     * 修复项：
     * 1. SQL注入 -> Spring Data JPA参数化查询
     * 2. 无事务 -> @Transactional + 悲观锁
     * 3. 资源泄漏 -> JPA自动管理连接生命周期
     * 4. 硬编码凭证 -> 外部化配置
     *
     * @param userId 用户ID
     * @param items  商品信息
     * @return 结账结果
     */
    @Transactional
    public CheckoutResponse checkout(Long userId, String items) {
        log.info("开始处理用户结账，userId={}, items={}", userId, items);

        // 使用悲观锁查询用户，防止并发扣款
        User user = userRepository.findByIdWithLock(userId)
                .orElseThrow(() -> new UserNotFoundException("用户不存在，ID: " + userId));

        // 计算费用（已抽取为独立服务）
        BigDecimal totalCost = orderService.calculateCost(items);
        log.debug("计算费用完成，totalCost={}", totalCost);

        // 余额校验
        if (user.getBalance().compareTo(totalCost) < 0) {
            log.warn("用户余额不足，userId={}, balance={}, totalCost={}", userId, user.getBalance(), totalCost);
            return CheckoutResponse.failure("余额不足");
        }

        // 扣减余额
        user.setBalance(user.getBalance().subtract(totalCost));
        userRepository.save(user);

        log.info("用户结账成功，userId={}, 扣减={}, 剩余余额={}", userId, totalCost, user.getBalance());
        return CheckoutResponse.success("结账成功", user.getBalance());
    }
}

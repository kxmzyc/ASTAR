package com.refactored.user.repository;

import com.refactored.user.entity.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import javax.persistence.LockModeType;
import java.util.Optional;

/**
 * 数据访问层 - 使用Spring Data JPA替代原生JDBC
 * 彻底消除SQL注入风险，所有查询均使用参数化绑定
 */
@Repository
public interface UserRepository extends JpaRepository<User, Long> {

    /**
     * 使用悲观锁查询用户，防止并发扣款时的竞态条件
     */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("SELECT u FROM User u WHERE u.id = :id")
    Optional<User> findByIdWithLock(@Param("id") Long id);
}

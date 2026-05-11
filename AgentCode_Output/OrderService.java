package com.refactored.user.service;

import org.springframework.stereotype.Service;

import java.math.BigDecimal;

/**
 * 订单/费用计算服务 - 从原始超级方法中抽取的独立关注点
 * 遵循单一职责原则，便于独立测试和扩展
 */
@Service
public class OrderService {

    /**
     * 根据商品信息计算总费用
     * TODO: 实现真实的费用计算逻辑，当前为迁移自遗留系统的模拟实现
     *
     * @param items 商品信息字符串（后续应重构为结构化的商品列表）
     * @return 总费用
     */
    public BigDecimal calculateCost(String items) {
        // 遗留逻辑迁移：原始代码返回固定值99.9
        // 生产环境应根据items解析商品并查询价格
        return new BigDecimal("99.90");
    }
}

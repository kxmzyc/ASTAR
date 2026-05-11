package com.refactored.user.dto;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;

/**
 * 结账请求DTO - 隔离外部输入与内部实体
 */
public class CheckoutRequest {

    @NotNull(message = "用户ID不能为空")
    private Long userId;

    @NotBlank(message = "商品信息不能为空")
    private String items;

    public CheckoutRequest() {}

    public CheckoutRequest(Long userId, String items) {
        this.userId = userId;
        this.items = items;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public String getItems() {
        return items;
    }

    public void setItems(String items) {
        this.items = items;
    }
}

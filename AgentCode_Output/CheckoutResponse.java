package com.refactored.user.dto;

import java.math.BigDecimal;

/**
 * 结账响应DTO
 */
public class CheckoutResponse {

    private boolean success;
    private String message;
    private BigDecimal remainingBalance;

    public CheckoutResponse() {}

    public CheckoutResponse(boolean success, String message, BigDecimal remainingBalance) {
        this.success = success;
        this.message = message;
        this.remainingBalance = remainingBalance;
    }

    public static CheckoutResponse success(String message, BigDecimal remainingBalance) {
        return new CheckoutResponse(true, message, remainingBalance);
    }

    public static CheckoutResponse failure(String message) {
        return new CheckoutResponse(false, message, null);
    }

    public boolean isSuccess() {
        return success;
    }

    public void setSuccess(boolean success) {
        this.success = success;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public BigDecimal getRemainingBalance() {
        return remainingBalance;
    }

    public void setRemainingBalance(BigDecimal remainingBalance) {
        this.remainingBalance = remainingBalance;
    }
}

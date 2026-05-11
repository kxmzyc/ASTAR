package com.legacy.system;
import java.sql.*;

public class UserManager {
    // 致命痛点1：硬编码数据库密码
    private static final String DB_URL = "jdbc:mysql://localhost:3306/old_db";
    private static final String USER = "root";
    private static final String PASS = "123456"; // 高危漏洞

    // 致命痛点2：超级方法，高耦合，无注释
    public String processUserDataAndCheckout(String userId, String items) {
        String result = "";
        try {
            Connection conn = DriverManager.getConnection(DB_URL, USER, PASS);
            Statement stmt = conn.createStatement();
            // 致命痛点3：存在 SQL 注入风险
            ResultSet rs = stmt.executeQuery("SELECT * FROM users WHERE id = " + userId);
            
            if (rs.next()) {
                double balance = rs.getDouble("balance");
                double totalCost = calculateCost(items); // 假设的黑盒计算
                if (balance >= totalCost) {
                    stmt.executeUpdate("UPDATE users SET balance = balance - " + totalCost + " WHERE id = " + userId);
                    result = "Success";
                } else {
                    result = "Insufficient Funds";
                }
            }
            conn.close();
        } catch (SQLException e) {
            e.printStackTrace();
            result = "System Error";
        }
        return result;
    }

    private double calculateCost(String items) {
        return 99.9; // 模拟逻辑
    }
}
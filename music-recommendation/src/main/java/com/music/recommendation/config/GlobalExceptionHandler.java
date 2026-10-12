package com.music.recommendation.config;

import com.music.recommendation.common.ApiResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.servlet.NoHandlerFoundException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

@ControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    /** 404：找不到匹配的 Handler (API 路径) */
    @ExceptionHandler(NoHandlerFoundException.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleHandlerNotFound(NoHandlerFoundException e) {
        String msg = "接口不存在: " + e.getRequestURL();
        log.warn("404 Not Found (Handler): {} {}", e.getHttpMethod(), e.getRequestURL());
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(ApiResponse.notFound(msg));
    }

    /** 404：找不到静态资源 (Spring Boot 3.x 静态资源 fallback) */
    @ExceptionHandler(NoResourceFoundException.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleResourceNotFound(NoResourceFoundException e) {
        String path = e.getResourcePath();
        log.warn("404 Not Found (Resource): {}", path);
        // 纯 API 路径直接返回 JSON 404，否则让 Spring Boot 默认错误页面处理
        if (path != null && path.startsWith("/api")) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND).body(ApiResponse.notFound("接口不存在: " + path));
        }
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(ApiResponse.notFound("资源不存在: " + path));
    }

    /** URL 参数类型错误：例如 /playlists/mine 匹配到 /playlists/{id} 时 "mine" 无法转 Long */
    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleTypeMismatch(MethodArgumentTypeMismatchException e) {
        String msg = "参数 '" + e.getName() + "' 值 '" + e.getValue() + "' 类型错误";
        log.warn("参数类型错误: name={}, value={}", e.getName(), e.getValue());
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(ApiResponse.badRequest(msg));
    }

    /** 通用兜底：500 内部错误 */
    @ExceptionHandler(Exception.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleException(Exception e) {
        log.error("未捕获的异常: {}", e.getMessage(), e);
        String msg = "服务器内部错误: " + e.getMessage();
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(ApiResponse.error(500, msg));
    }
}

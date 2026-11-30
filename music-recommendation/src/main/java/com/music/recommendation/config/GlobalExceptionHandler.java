package com.music.recommendation.config;

import com.music.recommendation.common.ApiResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.server.ResponseStatusException;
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

    /** Bug #5 修复：必填请求参数缺失 → HTTP 400 而非 500 */
    @ExceptionHandler(MissingServletRequestParameterException.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleMissingParam(MissingServletRequestParameterException e) {
        String msg = "缺少必填参数: " + e.getParameterName();
        log.warn("请求参数缺失: {}", e.getParameterName());
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(ApiResponse.badRequest(msg));
    }

    /**
     * 🟢 Bug #3 修复：Controller 显式抛出的 ResponseStatusException（如未登录 401、无权限 403 等）
     * 直接透传状态码和消息体，不被通用兜底处理器吞掉变成 500
     */
    @ExceptionHandler(ResponseStatusException.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleResponseStatusException(ResponseStatusException e) {
        log.warn("[{}] {}", e.getStatusCode(), e.getReason());
        return ResponseEntity.status(e.getStatusCode())
                .body(ApiResponse.error(e.getStatusCode().value(), e.getReason() != null ? e.getReason() : "请求被拒绝"));
    }

    /**
     * 通用兜底：500 内部错误
     *
     * 安全注意：e.getMessage() 可能包含数据库表名、SQL、类名、堆栈片段等内部实现细节
     * （比如 "Table 'xxx' doesn't exist"、"NullPointerException at ..."），
     * 这些信息不应泄露给客户端，否则会被攻击者用来摸清技术栈。
     * 完整堆栈只写服务端日志。
     */
    @ExceptionHandler(Exception.class)
    @ResponseBody
    public ResponseEntity<ApiResponse<Object>> handleException(Exception e) {
        // 服务端日志保留完整堆栈，方便排错
        log.error("未捕获的异常 [{}]: {}", e.getClass().getSimpleName(), e.getMessage(), e);
        // 返回给客户端的是通用提示，不暴露内部实现细节
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(ApiResponse.error(500, "服务器内部错误，请稍后重试或联系管理员"));
    }
}

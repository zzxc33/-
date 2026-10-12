// utils/util.js
// 通用工具函数

/**
 * 格式化数字（10000 → 1w）
 */
function formatNum(n) {
  if (!n) return '0';
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w';
  return n.toString();
}

module.exports = {
  formatNum
};

// pages/login/login.js
const api = require('../../utils/request.js');

/** 规范化 userInfo，确保 id/username/nickname 等关键字段存在 */
function normalizeUserInfo(rawUser) {
  if (!rawUser) return null;
  const u = rawUser;
  // 兼容后端返回 id 或 userId（驼峰/下划线/小写都兜底）
  const id = u.id ?? u.userId ?? u.user_id ?? null;
  const username = u.username ?? u.userName ?? '';
  const nickname = u.nickname ?? u.nickName ?? username;
  return {
    id,                             // 必须存在，否则后续接口全挂
    username,
    nickname,
    email: u.email ?? null,
    phone: u.phone ?? null,
    role: u.role ?? 'ROLE_USER',
    avatarUrl: u.avatarUrl ?? null
  };
}

Page({
  data: {
    isLogin: true,
    loading: false,
    form: {
      username: '',
      password: '',
      email: ''
    }
  },

  switchTab(e) {
    this.setData({ isLogin: e.currentTarget.value === 'login' });
  },

  onInput(e) {
    const field = e.currentTarget.dataset.field;
    this.setData({ [`form.${field}`]: e.detail.value });
  },

  async submit() {
    const { username, password, email } = this.data.form;
    if (!username || !password) {
      wx.showToast({ title: '请填写完整', icon: 'none' });
      return;
    }
    this.setData({ loading: true });
    try {
      const data = this.data.isLogin
        ? await api.login(username, password)
        : await api.register(username, password, email);

      if (!data || !data.token) {
        wx.showToast({ title: '登录响应异常', icon: 'none' });
        return;
      }
      const normalized = normalizeUserInfo(data.user);
      if (!normalized || !normalized.id) {
        console.error('[login] 后端返回 user 无 id，原始:', JSON.stringify(data.user));
        wx.showToast({ title: '用户信息异常', icon: 'none' });
        return;
      }
      wx.setStorageSync('token', data.token);
      wx.setStorageSync('userInfo', normalized);
      console.log('[login] 登录成功，写入 Storage:', JSON.stringify(normalized));

      wx.showToast({ title: this.data.isLogin ? '登录成功' : '注册成功', icon: 'success' });
      setTimeout(() => {
        wx.switchTab({ url: '/pages/index/index' });
      }, 800);
    } catch (e) {
      // toast 已弹
    }
    this.setData({ loading: false });
  }
});

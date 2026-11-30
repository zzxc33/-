// pages/mine/mine.js
const api = require('../../utils/request.js');

Page({
  data: {
    userInfo: null,
    likedSongs: [],
    recentSongs: []
  },

  onShow() {
    const token = wx.getStorageSync('token');
    const userInfo = wx.getStorageSync('userInfo');
    console.log('[mine] onShow →', { token: !!token, hasUser: !!userInfo, userId: userInfo && userInfo.id });
    this.setData({ userInfo });

    if (!token) {
      console.warn('[mine] 无 token → 未登录');
      return;
    }
    if (!userInfo || !userInfo.id) {
      // 有 token 但 userInfo 结构损坏（旧版本残留）→ 自动用 /me 补全
      console.warn('[mine] userInfo 异常，调 /api/auth/me 补全...');
      this.refreshUserFromToken(token);
      return;
    }
    this.loadData();
  },

  async refreshUserFromToken(token) {
    try {
      const fresh = await api.me();  // GET /api/auth/me 用 Authorization 头
      if (fresh && fresh.id) {
        wx.setStorageSync('userInfo', fresh);
        this.setData({ userInfo: fresh });
        console.log('[mine] /me 补全成功:', JSON.stringify(fresh));
        this.loadData();
      } else {
        console.error('[mine] /me 返回无 id:', JSON.stringify(fresh));
      }
    } catch (e) {
      console.error('[mine] /me 补全失败，可能 token 过期:', e);
      wx.removeStorageSync('token');
      wx.removeStorageSync('userInfo');
      this.setData({ userInfo: null });
      wx.showToast({ title: '登录已过期，请重新登录', icon: 'none' });
    }
  },

  async loadData() {
    const uid = this.data.userInfo && this.data.userInfo.id;
    console.log('[mine] loadData userId=', uid);
    if (!uid) {
      console.error('[mine] userInfo.id 缺失，跳过加载');
      return;
    }
    // 两个接口独立请求，互不影响（Promise.all 任一失败会全部丢失）
    api.likedSongs(uid).then(list => {
      this.setData({ likedSongs: list || [] });
    }).catch(e => console.error('[mine] likedSongs 失败', e));

    api.recentPlays(uid, 30).then(list => {
      console.log('[mine] recentPlays 返回', list ? list.length : 0, '首');
      if (list && list.length > 0) {
        console.log('[mine] 第一首样本:', JSON.stringify(list[0]));
      }
      this.setData({ recentSongs: list || [] });
    }).catch(e => console.error('[mine] recentPlays 失败', e));
  },

  goLogin() {
    wx.navigateTo({ url: '/pages/login/login' });
  },

  goDetail(e) {
    const song = e.currentTarget.dataset.song;
    wx.navigateTo({ url: `/pages/song-detail/song-detail?id=${song.id}` });
  },

  doLogout() {
    wx.showModal({
      title: '确认退出？',
      success: async (res) => {
        if (res.confirm) {
          await api.logout();
          wx.removeStorageSync('token');
          wx.removeStorageSync('userInfo');
          this.setData({ userInfo: null, likedSongs: [], recentSongs: [] });
          wx.showToast({ title: '已退出', icon: 'success' });
        }
      }
    });
  }
});

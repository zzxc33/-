// app.js
App({
  onLaunch() {
    console.debug('音乐推荐小程序启动');
    const token = wx.getStorageSync('token');
    if (token) {
      this.globalData.token = token;
    }
  },

  globalData: {
    // 开发环境：localhost（小程序"不校验合法域名"模式下可请求）
    // 生产环境：改为实际服务器 HTTPS 域名，如 'https://your-api.example.com'
    baseUrl: 'http://localhost:8080',
    token: '',
    userInfo: null
  }
});

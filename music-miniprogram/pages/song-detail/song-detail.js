// pages/song-detail/song-detail.js
const api = require('../../utils/request.js');
const { formatNum } = require('../../utils/util.js');

Page({
  data: {
    songId: null,
    song: null,
    related: [],
    isLiked: false,
    comments: [],
    commentText: '',
    sourceReason: ''
  },

  onLoad(options) {
    const reason = options.reason ? decodeURIComponent(options.reason) : '';
    this.setData({ songId: options.id, sourceReason: reason });
    this.loadDetail();
  },

  async loadDetail() {
    try {
      const data = await api.songDetail(this.data.songId);
      this.setData({
        song: data.song,
        related: data.related || []
      });
      // 检查点赞状态
      const userInfo = wx.getStorageSync('userInfo');
      if (userInfo) {
        try {
          const liked = await api.likedSongs(userInfo.id);
          const isLiked = liked.some(s => s.id === this.data.songId);
          this.setData({ isLiked });
        } catch (e) {
          console.debug('检查点赞状态失败', e);
        }
      }
      this.loadComments();
    } catch (e) {
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  async loadComments() {
    try {
      const comments = await api.getComments(this.data.songId);
      this.setData({ comments: comments || [] });
    } catch (e) {
      console.debug('加载评论失败', e);
    }
  },

  onCommentInput(e) {
    this.setData({ commentText: e.detail.value });
  },

  async submitComment() {
    const content = (this.data.commentText || '').trim();
    if (!content) {
      wx.showToast({ title: '请输入评论内容', icon: 'none' });
      return;
    }
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo) {
      wx.showToast({ title: '请先登录', icon: 'none' });
      setTimeout(() => wx.navigateTo({ url: '/pages/login/login' }), 600);
      return;
    }
    try {
      const comment = await api.addComment(this.data.songId, content);
      this.setData({
        comments: [comment, ...this.data.comments],
        commentText: ''
      });
      wx.showToast({ title: '评论成功', icon: 'none' });
    } catch (e) {
      console.debug('发布评论失败', e);
    }
  },

  async toggleCommentLike(e) {
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo) {
      wx.showToast({ title: '请先登录', icon: 'none' });
      setTimeout(() => wx.navigateTo({ url: '/pages/login/login' }), 600);
      return;
    }
    const id = e.currentTarget.dataset.id;
    const index = e.currentTarget.dataset.index;
    try {
      const data = await api.likeComment(id);
      const comments = this.data.comments.slice();
      const c = comments[index];
      if (c) {
        c.isLikedByCurrentUser = data.liked;
        c.likeCount = data.likeCount;
        this.setData({ comments });
      }
    } catch (e) {
      console.debug('点赞评论失败', e);
    }
  },

  deleteComment(e) {
    const id = e.currentTarget.dataset.id;
    const index = e.currentTarget.dataset.index;
    wx.showModal({
      title: '删除评论',
      content: '确定删除这条评论吗？',
      success: async (res) => {
        if (!res.confirm) return;
        try {
          await api.deleteComment(id);
          const comments = this.data.comments.slice();
          comments.splice(index, 1);
          this.setData({ comments });
          wx.showToast({ title: '已删除', icon: 'none' });
        } catch (e) {
          console.debug('删除评论失败', e);
        }
      }
    });
  },

  async toggleLike() {
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo) {
      wx.showToast({ title: '请先登录', icon: 'none' });
      setTimeout(() => wx.navigateTo({ url: '/pages/login/login' }), 600);
      return;
    }
    try {
      const data = await api.toggleLike(this.data.songId, userInfo.id);
      this.setData({ isLiked: data.liked });
      wx.showToast({ title: data.liked ? '已点赞' : '已取消', icon: 'none' });
    } catch (e) {
      console.debug('点赞操作失败', e);
    }
  },

  playSong() {
    const externalUrl = this.data.song && this.data.song.externalUrl;
    if (externalUrl) {
      wx.setClipboardData({
        data: externalUrl,
        success: () => {
          wx.showModal({
            title: '播放提示',
            content: '歌曲链接已复制到剪贴板，可在浏览器中打开网易云音乐试听。',
            showCancel: false,
            confirmText: '好的'
          });
        }
      });
    }
  },

  goRelated(e) {
    const id = e.currentTarget.dataset.id;
    this.setData({ songId: id, isLiked: false, song: null, related: [] });
    this.loadDetail();
    wx.pageScrollTo({ scrollTop: 0 });
  },

  formatNum(n) {
    return formatNum(n);
  }
});

const { defineConfig } = require('@vue/cli-service');

module.exports = defineConfig({
  transpileDependencies: true,
  publicPath: '/validator/',
});

/*
const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: true,
  publicPath: '/dss/',
  devServer: {
    //allowedHosts: 'all',}
    allowedHosts: [
      'localhost',
      '192.168.50.229',
      '192.168.1.77',
      'robetarme.icelab.cloud'
    ],
    client: {
      webSocketURL: 'auto://0.0.0.0:0/ws'
    }
  },
});
*/
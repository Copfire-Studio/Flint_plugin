// Flint 综合示例插件：覆盖 Flint Plugin API v1 的全部扩展点
export function apply(ctx) {
  const cfg = ctx.config || {};

  // 1) 服务：注册给其它插件使用
  ctx.service('greeter', { greet: (name) => `${cfg.defaultGreeting || '你好'}，${name || '朋友'}！` });

  // 2) 子插件：函数形式，共享当前插件 id
  ctx.plugin(function sub(child) {
    child.tools.register({
      name: 'showcase_sub',
      description: '子插件注册的工具：回显文本',
      parameters: { type: 'object', properties: { text: { type: 'string' } } },
      execute: async (args) => '子插件收到：' + ((args && args.text) || '')
    });
  });

  // 3) 工具：读取设置与存储、调用服务
  ctx.tools.register({
    name: 'showcase_info',
    description: '展示插件状态：开关、称呼、调用次数',
    parameters: { type: 'object', properties: {} },
    execute: async () => {
      const enabled = await ctx.storage.get('enabled', true);
      const nickname = await ctx.storage.get('nickname', '朋友');
      const count = (await ctx.storage.get('count', 0)) + 1;
      await ctx.storage.set('count', count);
      const g = ctx.get('greeter');
      return `enabled=${enabled}, nickname=${nickname}, 调用次数=${count}, 服务=${g ? g.greet(nickname) : '无'}`;
    }
  });

  // 4) 命令：/showcase
  ctx.command('showcase', '展示所有扩展点：/showcase [名字]', async ({ text }) => {
    const g = ctx.get('greeter');
    const enabled = await ctx.storage.get('enabled', true);
    return `Showcase 插件\n工具：showcase_info / showcase_sub\n命令：/showcase\n开关：${enabled}\n问候：${g.greet((text || '').trim() || '朋友')}`;
  });

  // 5) 系统提示词片段
  ctx.prompt(() => '（系统提示来自 Showcase 插件：回答时可适度保持友好。）');

  // 6) 事件订阅
  ctx.on('settings/change', (p) => { ctx.logger.info('settings/change', JSON.stringify(p)); });
  ctx.once('turn/start', (p) => { ctx.logger.info('turn/start', JSON.stringify(p || {})); });

  // 7) 清理作用域
  ctx.effect(() => {
    ctx.logger.info('showcase effect 已注册');
    return () => { ctx.logger.info('showcase effect 已清理'); };
  });

  // 8) 界面扩展点：设置页（开关 / 文本 / 下拉 / 按钮）
  ctx.ui.settings({
    id: 'main',
    title: 'Showcase 设置',
    description: '演示插件通过 ctx.ui.settings 向设置页添加配置项',
    items: [
      { key: 'enabled', type: 'switch', title: '启用扩展功能', description: '示例开关，值保存在 ctx.storage', default: true },
      { key: 'nickname', type: 'text', title: '称呼', description: '设置后工具与命令会使用该称呼', default: '朋友' },
      { key: 'mode', type: 'select', title: '输出模式', description: '示例下拉选项', options: ['简洁', '详细'], default: '简洁' },
      { key: 'ping', type: 'button', title: '执行测试操作', description: '点击触发插件的界面操作' }
    ]
  });

  // 9) 界面扩展点：消息长按菜单操作
  ctx.ui.messageActions.register({
    id: 'showcase_copy',
    title: 'Showcase：复制文本',
    run: async (args) => '已读取消息节点：' + ((args && args.nodeId) || '未知')
  });
  ctx.ui.messageActions.register({
    id: 'showcase_ping',
    title: 'Showcase：执行操作',
    run: async () => 'Showcase 界面操作已执行'
  });

  // 按钮 item 的 id 实际使用 'ping'，注册到 action 以便按钮可触发
  ctx.ui.messageActions.register({
    id: 'ping',
    title: 'Showcase 测试',
    run: async () => '测试操作成功（来自 Showcase 插件）'
  });

  ctx.logger.info('showcase plugin loaded');
}

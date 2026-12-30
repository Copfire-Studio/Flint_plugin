// Flint 示例插件：工具 + 命令
export function apply(ctx) {
  const defName = (ctx.config && ctx.config.defaultName) || "世界";

  ctx.tools.register({
    name: "hello",
    description: "打个招呼。可以传 name 指定称呼。",
    parameters: {
      type: "object",
      properties: {
        name: { type: "string", description: "要打招呼的人，默认 世界" }
      }
    },
    execute: async (args) => {
      const who = (args && args.name) || defName;
      return "你好，" + who + "！";
    }
  });

  if (ctx.command) {
    ctx.command("hello", "打个招呼：/hello 名字", async ({ text }) => {
      return "你好，" + (text || defName) + "！";
    });
  }

  if (ctx.logger) ctx.logger.info("hello plugin loaded");
}

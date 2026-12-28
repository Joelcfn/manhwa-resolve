import { Bridge } from "../vendor/resolve/src/bridge.ts";
import { installBridge, bridgeSource } from "../vendor/resolve/src/install.ts";
import { scriptsDir, BRIDGE_FILE, stateDir } from "../vendor/resolve/src/paths.ts";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

try {
  const cmd = process.argv[2];
  const bridge = new Bridge();
  let result;
  if (cmd === "install") {
    const target = join(scriptsDir(), BRIDGE_FILE);
    if (existsSync(target) && readFileSync(target,"utf8").replaceAll("\r\n","\n") !== readFileSync(bridgeSource,"utf8").replace("@@STATE_DIR@@",stateDir()).replaceAll("\r\n","\n")) {
      result = { aviso: "Ponte existente diferente. Foi preservada.", target };
    } else {
      result = await installBridge();
    }
  } else if (cmd === "project_info") {
    result = await bridge.lua("local p=project() assert(p,'Abra um projeto') return {project=p:GetName()}", 15000);
  } else if (cmd === "run_lua") {
    result = await bridge.lua(readFileSync(0, "utf8"), 260000);
  } else {
    throw Error("Operação desconhecida");
  }
  console.log(JSON.stringify(result));
} catch (err) {
  console.error(err.message);
  process.exitCode = 1;
}

import { CopilotClient } from "@microsoft/copilot-sdk";

const client = new CopilotClient({ mode: "coding-agent" });
try {
  await client.start();
  const { quotaSnapshots } = await client.rpc.account.getQuota();
  console.log(JSON.stringify(quotaSnapshots));
} finally {
  await client.stop();
}

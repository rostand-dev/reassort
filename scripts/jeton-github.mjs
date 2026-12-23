#!/usr/bin/env node
// Crée un jeton GitHub d'une heure, limité à ce dépôt, pour l'App des agents.
//
//   GH_TOKEN="$(node scripts/jeton-github.mjs)" gh pr create …
//   git config credential.https://github.com.helper "!node scripts/jeton-github.mjs"
//
// Variables attendues : GH_APP_ID et GH_APP_PRIVATE_KEY (contenu du fichier .pem).
import { createSign } from "node:crypto";

const REPO = process.env.GH_APP_REPO ?? "rostand-dev/reassort";
const API = process.env.GH_API_URL ?? "https://api.github.com";

const base64url = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");

function appJwt(appId, privateKey) {
  const now = Math.floor(Date.now() / 1000);
  const body = `${base64url({ alg: "RS256", typ: "JWT" })}.${base64url({ iat: now - 60, exp: now + 540, iss: appId })}`;
  return `${body}.${createSign("RSA-SHA256").update(body).sign(privateKey, "base64url")}`;
}

async function call(path, jwt, body) {
  const response = await fetch(`${API}${path}`, {
    method: body ? "POST" : "GET",
    headers: { accept: "application/vnd.github+json", authorization: `Bearer ${jwt}`, "user-agent": "reassort-agents" },
    body: body && JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`GitHub répond ${response.status} sur ${path}`);
  return response.json();
}

async function createToken() {
  const appId = process.env.GH_APP_ID;
  // Un secret collé sur une seule ligne garde souvent ses « \n » en toutes lettres.
  const privateKey = process.env.GH_APP_PRIVATE_KEY?.replaceAll("\\n", "\n");
  if (!appId || !privateKey) throw new Error("GH_APP_ID ou GH_APP_PRIVATE_KEY manque");
  const jwt = appJwt(appId, privateKey);
  const installation = await call(`/repos/${REPO}/installation`, jwt);
  const { token } = await call(`/app/installations/${installation.id}/access_tokens`, jwt, {
    repositories: [REPO.split("/")[1]],
  });
  return token;
}

try {
  const action = process.argv[2];
  if (!action) console.log(await createToken());
  else if (action === "get") console.log(`username=x-access-token\npassword=${await createToken()}`);
  // git appelle aussi « store » et « erase » : il n'y a rien à garder ni à effacer.
} catch (error) {
  console.error(`Jeton GitHub indisponible : ${error.message}`);
  process.exit(1);
}

import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

import "../../runtime/UI/test/product-identity-setup";
import { NniPublicKeyDisplay } from "../../runtime/UI/src/components/NniPublicKeyDisplay";
import { formatNniOwnerPublicKey } from "../../runtime/UI/src/lib/nni-owner-public-key";

const requireSharedUi = createRequire(new URL("../../runtime/UI/package.json", import.meta.url));
const react = requireSharedUi("react");
const { act, create } = requireSharedUi("react-test-renderer");
const fixtureKey = "5p78kHbL33Rn3JWkTWRE2B9uz6gy4r1KbfAKLNQGE3ovLY8E9M";

test("wallet account display and clipboard keep the complete PUB_K1 prefix", async () => {
  const navigator = Object.getOwnPropertyDescriptor(globalThis, "navigator");
  const reactBinding = Object.getOwnPropertyDescriptor(globalThis, "React");
  const actEnvironment = Object.getOwnPropertyDescriptor(globalThis, "IS_REACT_ACT_ENVIRONMENT");
  let copied = "";
  Object.defineProperty(globalThis, "React", { value: react, configurable: true });
  Object.defineProperty(globalThis, "IS_REACT_ACT_ENVIRONMENT", { value: true, configurable: true });
  Object.defineProperty(globalThis, "navigator", {
    configurable: true,
    value: { clipboard: { async writeText(value: string) { copied = value; } } },
  });

  let view: ReturnType<typeof create> | undefined;
  try {
    const fullKey = `PUB_K1_${fixtureKey}`;
    await act(async () => {
      view = create(react.createElement(NniPublicKeyDisplay, {
        value: formatNniOwnerPublicKey(fixtureKey),
        t: (_zh: string, en: string) => en,
        copyButton: "compact",
        allowFormatSwitch: false,
      }));
    });
    assert.ok(view);
    assert.equal(view.root.findByType("code").props.title, fullKey);
    assert.equal(view.root.findByType("code").children.join(""), fullKey);
    await act(async () => view?.root.findByType("button").props.onClick());
    assert.equal(copied, fullKey);
  } finally {
    await act(async () => view?.unmount());
    if (reactBinding) Object.defineProperty(globalThis, "React", reactBinding);
    else Reflect.deleteProperty(globalThis, "React");
    if (navigator) Object.defineProperty(globalThis, "navigator", navigator);
    else Reflect.deleteProperty(globalThis, "navigator");
    if (actEnvironment) Object.defineProperty(globalThis, "IS_REACT_ACT_ENVIRONMENT", actEnvironment);
    else Reflect.deleteProperty(globalThis, "IS_REACT_ACT_ENVIRONMENT");
  }
});

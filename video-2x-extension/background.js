"use strict";

const STORAGE_KEY = "enabled";
const DEFAULT_ENABLED = true;

async function getEnabled() {
  const result = await chrome.storage.local.get({ [STORAGE_KEY]: DEFAULT_ENABLED });
  return Boolean(result[STORAGE_KEY]);
}

async function updateBadge(enabled) {
  try {
    await chrome.action.setBadgeText({ text: enabled ? "2x" : "OFF" });
    await chrome.action.setBadgeBackgroundColor({
      color: enabled ? "#16A34A" : "#6B7280"
    });
    if (chrome.action.setBadgeTextColor) {
      await chrome.action.setBadgeTextColor({ color: "#FFFFFF" });
    }
    await chrome.action.setTitle({
      title: enabled
        ? "Always 2x Video: ĐANG BẬT (2x) — Bấm để tắt về 1x"
        : "Always 2x Video: ĐANG TẮT (1x) — Bấm để bật 2x"
    });
  } catch (_) {
    // Bỏ qua lỗi UI tạm thời khi trình duyệt đang khởi tạo
  }
}

async function syncBadgeFromStorage() {
  const enabled = await getEnabled();
  await updateBadge(enabled);
}

chrome.runtime.onInstalled.addListener(async () => {
  const stored = await chrome.storage.local.get(STORAGE_KEY);
  if (typeof stored[STORAGE_KEY] !== "boolean") {
    await chrome.storage.local.set({ [STORAGE_KEY]: DEFAULT_ENABLED });
    await updateBadge(DEFAULT_ENABLED);
    return;
  }
  await updateBadge(stored[STORAGE_KEY]);
});

chrome.runtime.onStartup.addListener(() => {
  syncBadgeFromStorage();
});

chrome.action.onClicked.addListener(async () => {
  const nextEnabled = !(await getEnabled());
  await chrome.storage.local.set({ [STORAGE_KEY]: nextEnabled });
  await updateBadge(nextEnabled);
});

chrome.storage.onChanged.addListener((changes, areaName) => {
  if (areaName === "local" && changes[STORAGE_KEY]) {
    updateBadge(Boolean(changes[STORAGE_KEY].newValue));
  }
});

// Đồng bộ badge mỗi khi service worker thức dậy
syncBadgeFromStorage();

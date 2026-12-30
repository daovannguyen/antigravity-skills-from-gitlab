(() => {
  "use strict";

  const STORAGE_KEY = "enabled";
  const TARGET_RATE = 2;
  const NORMAL_RATE = 1;
  const VIDEO_EVENTS = [
    "play",
    "playing",
    "loadedmetadata",
    "loadeddata",
    "durationchange",
    "canplay",
    "ratechange"
  ];

  const hostname = window.location.hostname.toLowerCase();
  const isTikTok = hostname === "tiktok.com" || hostname.endsWith(".tiktok.com");
  const isYouTube = hostname === "youtube.com" || hostname.endsWith(".youtube.com");
  const isFacebook = hostname === "facebook.com" || hostname.endsWith(".facebook.com");

  let isEnabled = true;

  const observedVideos = new WeakSet();
  const trackedVideos = new Set();
  const observedRoots = new WeakSet();

  /**
   * Nhận diện livestream theo thuộc tính HTML5 media chuẩn kết hợp tín hiệu an toàn của từng nền tảng.
   */
  function isLiveVideo(video) {
    // Tiêu chuẩn HTML5: luồng HLS/DASH live có duration === Infinity
    if (video.duration === Infinity) {
      return true;
    }

    const path = window.location.pathname.toLowerCase();

    if (isYouTube) {
      const player = video.closest(".html5-video-player");
      if (player && player.classList.contains("ytp-live")) {
        return true;
      }
      return false;
    }

    if (isTikTok) {
      if (path === "/live" || path.startsWith("/live/") || /^\/@[^/]+\/live(\/|$)/.test(path)) {
        return true;
      }
      const card = video.closest("[data-e2e='recommend-list-item-container'], article, section");
      if (card && card.querySelector("[data-e2e='live-tag'], [data-e2e='feed-live']")) {
        return true;
      }
      return false;
    }

    if (isFacebook) {
      if (path === "/live" || path.startsWith("/live/")) {
        return true;
      }
      // Kiểm tra nhãn Live trong phạm vi tối đa 8 cấp cha gần nhất để tránh quét nhầm bài viết khác trên Feed
      let ancestor = video.parentElement;
      for (let depth = 0; depth < 8 && ancestor; depth += 1) {
        if (ancestor.querySelector("[aria-label='Live' i], [aria-label='Trực tiếp' i]")) {
          return true;
        }
        ancestor = ancestor.parentElement;
      }
      return false;
    }

    return false;
  }

  /**
   * Áp dụng tốc độ phát mong muốn, có kiểm tra giá trị hiện tại để tránh vòng lặp sự kiện ratechange.
   */
  function applyRate(video) {
    if (!(video instanceof HTMLVideoElement)) {
      return;
    }

    const desiredRate = isEnabled && !isLiveVideo(video) ? TARGET_RATE : NORMAL_RATE;

    try {
      if (video.defaultPlaybackRate !== desiredRate) {
        video.defaultPlaybackRate = desiredRate;
      }
      if (video.playbackRate !== desiredRate) {
        video.playbackRate = desiredRate;
      }
    } catch (_) {
      // Bỏ qua nếu video đang trong trạng thái chưa sẵn sàng thay đổi playbackRate
    }
  }

  function handleVideoEvent(event) {
    applyRate(event.currentTarget);
  }

  function attachVideo(video) {
    if (!(video instanceof HTMLVideoElement)) {
      return;
    }

    if (!observedVideos.has(video)) {
      observedVideos.add(video);
      trackedVideos.add(video);
      for (const eventName of VIDEO_EVENTS) {
        video.addEventListener(eventName, handleVideoEvent, true);
      }
    }

    applyRate(video);
  }

  const mutationObserver = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      for (const node of mutation.addedNodes) {
        if (node.nodeType === Node.ELEMENT_NODE) {
          scanElement(node);
        }
      }
    }
  });

  function observeRoot(root) {
    if (!root || observedRoots.has(root)) {
      return;
    }
    observedRoots.add(root);
    try {
      mutationObserver.observe(root, {
        childList: true,
        subtree: true
      });
    } catch (_) {
      // Bỏ qua nếu node không hỗ trợ observe
    }
  }

  function scanElement(element) {
    if (!element || element.nodeType !== Node.ELEMENT_NODE) {
      return;
    }

    if (element instanceof HTMLVideoElement) {
      attachVideo(element);
    }

    if (element.shadowRoot) {
      observeRoot(element.shadowRoot);
      scanRoot(element.shadowRoot);
    }

    if (typeof element.querySelectorAll === "function") {
      const videos = element.querySelectorAll("video");
      for (const video of videos) {
        attachVideo(video);
      }
    }
  }

  function scanRoot(root) {
    if (!root || typeof root.querySelectorAll !== "function") {
      return;
    }
    const videos = root.querySelectorAll("video");
    for (const video of videos) {
      attachVideo(video);
    }
  }

  function applyToAllVideos() {
    // Dọn dẹp các video đã bị gỡ khỏi DOM để tránh giữ tham chiếu thừa
    for (const video of trackedVideos) {
      if (!video.isConnected) {
        trackedVideos.delete(video);
      } else {
        applyRate(video);
      }
    }
    scanRoot(document);
  }

  function startObserving() {
    if (document.documentElement) {
      observeRoot(document.documentElement);
      applyToAllVideos();
    } else {
      window.addEventListener(
        "DOMContentLoaded",
        () => {
          if (document.documentElement) {
            observeRoot(document.documentElement);
          }
          applyToAllVideos();
        },
        { once: true }
      );
    }
  }

  function initStorageSync() {
    if (!chrome || !chrome.storage || !chrome.storage.local) {
      startObserving();
      return;
    }

    try {
      chrome.storage.local.get({ [STORAGE_KEY]: true }, (result) => {
        if (chrome.runtime && chrome.runtime.lastError) {
          startObserving();
          return;
        }
        isEnabled = Boolean(result[STORAGE_KEY]);
        startObserving();
      });

      chrome.storage.onChanged.addListener((changes, areaName) => {
        if (areaName === "local" && changes[STORAGE_KEY]) {
          isEnabled = Boolean(changes[STORAGE_KEY].newValue);
          applyToAllVideos();
        }
      });
    } catch (_) {
      startObserving();
    }
  }

  // Hỗ trợ điều hướng SPA (đặc biệt trên YouTube & các trang cuộn feed vô hạn)
  window.addEventListener("yt-navigate-finish", applyToAllVideos, true);
  window.addEventListener("popstate", applyToAllVideos, true);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) {
      applyToAllVideos();
    }
  });

  initStorageSync();
})();

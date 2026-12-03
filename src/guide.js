(() => {
  "use strict";
  const casLab = document.getElementById("cas-lab");
  const casOutput = document.getElementById("cas-output");
  function setLatency(profile) {
    const [rate, cl] = profile.split(",").map(Number);
    const ns = ((cl * 2000) / rate).toFixed(2);
    const bandwidth = ((rate * 16) / 1000).toFixed(1);
    casOutput.querySelector(".formula").textContent =
      cl + " × 2000 ÷ " + rate + " ≈ " + ns + " ns";
    casOutput.querySelector(".result").textContent =
      "DRAM 时钟 " +
      rate / 2 +
      " MHz。两条 64 位通道合计，每秒理论上限 " +
      bandwidth +
      " GB。";
  }

  function showCase(group, key, value) {
    group.querySelectorAll("[data-" + key + "-view]").forEach((panel) => {
      panel.hidden = panel.getAttribute("data-" + key + "-view") !== value;
    });
  }

  const vnSteps = {
    fetch: [
      "cpu",
      "程序计数器指向下一条指令，控制器取回并译码。这里先读角色当前高度。",
    ],
    load: [
      "memory",
      "读出当前高度 12 和位移 4，送入 CPU 寄存器。命中缓存时，读数可以在缓存层完成。",
    ],
    add: ["cpu", "运算器把寄存器里的 12 和 4 相加，结果 16 先留在寄存器里。"],
    write: [
      "memory",
      "存回后，这个线程再读同一地址会看到高度 16。新值可以暂留缓存，后续绘图使用更新的位置。",
    ],
  };

  function setVonNeumann(step) {
    const [active, message] = vnSteps[step];
    const lab = document.getElementById("vn-lab");
    lab
      .querySelectorAll("[data-unit]")
      .forEach((unit) =>
        unit.classList.toggle("is-active", unit.dataset.unit === active),
      );
    lab.querySelector("[data-field='height']").textContent =
      step === "write" ? "16" : "12";
    document.getElementById("vn-result").textContent = message;
  }

  const samples = {
    100: ["2560 × 1440", "100%"],
    75: ["1920 × 1080", "56.25%"],
    50: ["1280 × 720", "25%"],
  };
  function setSampling(scale) {
    const output = document.getElementById("sample-output");
    const [size, share] = samples[scale];
    showCase(output, "scale", scale);
    output.querySelector(".result").textContent =
      scale + "% · 内部 " + size + " · 原生像素数的 " + share;
  }

  function enableChoices(lab, key, update) {
    const buttons = [...lab.querySelectorAll(".controls button")];
    function choose(selected) {
      buttons.forEach((button) =>
        button.setAttribute("aria-pressed", String(button === selected)),
      );
      update(selected.dataset[key]);
    }
    buttons.forEach((button) =>
      button.addEventListener("click", () => choose(button)),
    );
    choose(
      buttons.find((button) => button.getAttribute("aria-pressed") === "true"),
    );
  }
  const capacityOutput = document.getElementById("capacity-output");
  enableChoices(document.getElementById("capacity-lab"), "stage", (key) =>
    showCase(capacityOutput, "stage", key),
  );
  const branchOutput = document.getElementById("branch-output");
  enableChoices(document.getElementById("branch-lab"), "branch", (key) =>
    showCase(branchOutput, "branch", key),
  );
  const writeOutput = document.getElementById("write-cache-output");
  enableChoices(document.getElementById("write-cache-lab"), "ssdspace", (key) =>
    showCase(writeOutput, "ssdspace", key),
  );
  const aspectOutput = document.getElementById("aspect-output");
  enableChoices(document.getElementById("aspect-lab"), "aspect", (key) =>
    showCase(aspectOutput, "aspect", key),
  );

  const pipeLab = document.getElementById("pipeline-lab");
  const pipeClock = document.getElementById("pipe-clock");
  const pipeNumber = document.getElementById("pipe-number");
  const pipeReadout = document.getElementById("pipe-readout");
  const actions = [
    ["第 1 拍", "第一条指令刚取进来。"],
    ["第 2 拍", "横坐标正在译码，高度正在取指。"],
    ["第 3 拍", "横坐标正在执行，高度正在译码，冷却正在取指。还没有指令退休。"],
    [
      "第 4 拍",
      "横坐标退休，高度正在执行，冷却正在译码，动画正在取指。四个阶段都在工作。",
    ],
    ["第 5 拍", "高度退休，冷却正在执行，动画正在译码。累计完成两条。"],
    ["第 6 拍", "冷却退休，动画正在执行。累计完成三条。"],
    ["第 7 拍", "动画退休。四条指令全部完成。"],
  ];
  function selectCycle() {
    const cycle = Number(pipeClock.value);
    const [label, message] = actions[cycle - 1];
    pipeLab.querySelectorAll("[data-cycle]").forEach((cell) => {
      cell.classList.toggle("now", Number(cell.dataset.cycle) === cycle);
    });
    pipeClock.setAttribute("aria-valuetext", label);
    pipeNumber.textContent = label;
    pipeReadout.textContent = label + "，" + message;
  }
  pipeClock.addEventListener("input", selectCycle);
  selectCycle();
  enableChoices(casLab, "profile", setLatency);
  enableChoices(document.getElementById("vn-lab"), "vn", setVonNeumann);
  enableChoices(document.getElementById("sampling-lab"), "scale", setSampling);
  enableChoices(document.getElementById("effect-lab"), "effect", (value) =>
    showCase(document.getElementById("effect-output"), "effect", value),
  );
  enableChoices(document.getElementById("channel-lab"), "channel", (value) =>
    showCase(document.getElementById("channel-output"), "channel", value),
  );
  const motionOutput = document.getElementById("screen-motion-output");
  let screenHz = 240;
  let lightMode = "hold";

  function drawScreenMotion() {
    const period = 1000 / screenHz;
    const onTime = lightMode === "hold" ? period : 1;
    const blur = (960 * onTime) / 1000;
    const ruler = motionOutput.querySelector(".light-ruler");
    ruler.style.setProperty("--period", (60 / screenHz) * 100 + "%");
    ruler.style.setProperty("--off", ((period - onTime) / period) * 100 + "%");
    motionOutput.querySelector(".result").textContent =
      screenHz +
      " Hz · 每帧 " +
      period.toFixed(2) +
      " ms · 发光 " +
      onTime.toFixed(2) +
      " ms · 理想追视模糊宽度约 " +
      blur.toFixed(2) +
      " 像素";
  }

  enableChoices(
    document.getElementById("screen-rate-controls"),
    "hz",
    (value) => {
      screenHz = Number(value);
      drawScreenMotion();
    },
  );
  enableChoices(
    document.getElementById("screen-light-controls"),
    "light",
    (value) => {
      lightMode = value;
      drawScreenMotion();
    },
  );

  enableChoices(document.getElementById("mouse-edpi"), "edpi", (value) => {
    const [dpi, sensitivity] = value.split(",").map(Number);
    const edpi = dpi * sensitivity;
    const output = document.getElementById("edpi-output");
    output.querySelector(".formula").textContent =
      dpi + " × " + sensitivity + " = " + edpi + " eDPI";
    output.querySelector(".result").textContent =
      "移动一英寸产生约 " +
      dpi +
      " 个原始计数。以第一组为基准，转角是 " +
      edpi / 960 +
      " 倍。";
  });

  function prepareFlipbook(book) {
    const frames = [...book.querySelectorAll(".shot")];
    const play = book.querySelector("[data-play]");
    const back = book.querySelector("[data-back]");
    const next = book.querySelector("[data-next]");
    const announcement = book.querySelector("[data-step-announce]");
    let current = 0;
    let timer = null;
    function draw(index, announce) {
      current = index;
      frames.forEach((frame, i) => {
        frame.hidden = i !== current;
      });
      back.disabled = current === 0;
      next.disabled = current === frames.length - 1;
      if (announce)
        announcement.textContent =
          frames[current].querySelector("figcaption").textContent;
    }
    function pause() {
      if (timer !== null) window.clearInterval(timer);
      timer = null;
      play.textContent =
        current === frames.length - 1 ? "重新播放" : "播放动图";
    }
    function step(direction) {
      draw(Math.min(frames.length - 1, Math.max(0, current + direction)), true);
      pause();
    }
    back.addEventListener("click", () => step(-1));
    next.addEventListener("click", () => step(1));
    play.addEventListener("click", () => {
      if (timer !== null) {
        pause();
        return;
      }
      if (current === frames.length - 1) draw(0, false);
      play.textContent = "暂停";
      timer = window.setInterval(() => {
        draw(current + 1, false);
        if (current === frames.length - 1) pause();
      }, 1350);
    });
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) pause();
    });
    draw(0, false);
  }
  document.querySelectorAll(".flipbook").forEach(prepareFlipbook);
  document.documentElement.classList.add("enhanced");

  const sections = [...document.querySelectorAll("main > section.chapter")];
  const navLinks = [...document.querySelectorAll(".index ol a")];
  let scheduled = false;
  function markChapter() {
    scheduled = false;
    const threshold = Math.min(180, window.innerHeight * 0.3);
    let current = 0;
    for (let index = 0; index < sections.length; index++) {
      if (sections[index].getBoundingClientRect().top > threshold) break;
      current = index;
    }
    if (
      window.scrollY + window.innerHeight >=
      document.documentElement.scrollHeight - 2
    ) {
      current = sections.length - 1;
    }
    navLinks.forEach((link, index) => {
      if (index === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  function queueMark() {
    if (!scheduled) {
      scheduled = true;
      window.requestAnimationFrame(markChapter);
    }
  }
  const languageLink = document.querySelector(".language-link");
  function revealDestination() {
    languageLink.hash = window.location.hash;
    const target = document.getElementById(window.location.hash.slice(1));
    if (target) {
      let details = target.closest("details");
      while (details) {
        details.open = true;
        details = details.parentElement.closest("details");
      }
    }
    queueMark();
  }
  window.addEventListener("scroll", queueMark, { passive: true });
  window.addEventListener("resize", queueMark);
  window.addEventListener("hashchange", revealDestination);
  revealDestination();

  let closedForPrint = null;
  window.addEventListener("beforeprint", () => {
    if (closedForPrint !== null) return;
    closedForPrint = [...document.querySelectorAll("main details:not([open])")];
    closedForPrint.forEach((details) => {
      details.open = true;
    });
  });
  window.addEventListener("afterprint", () => {
    if (closedForPrint === null) return;
    closedForPrint.forEach((details) => {
      details.open = false;
    });
    closedForPrint = null;
    queueMark();
  });
})();

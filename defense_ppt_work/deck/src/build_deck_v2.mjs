/** @jsxRuntime automatic */
/** @jsxImportSource @oai/artifact-tool/presentation-jsx */

import {
  Presentation,
  PresentationFile,
  row,
  column,
  grid,
  layers,
  panel,
  text,
  image,
  shape,
  chart,
  rule,
  fill,
  hug,
  fixed,
  wrap,
  grow,
  fr,
} from "@oai/artifact-tool";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const W = 1920;
const H = 1080;
const media = "scratch/assets";
const out = "output/neuroLite_yolo_defense_v2.pptx";
const previewDir = "scratch/previews_v2";

const C = {
  ink: "#142338",
  muted: "#52637A",
  quiet: "#7A899C",
  paper: "#F7FAFC",
  white: "#FFFFFF",
  blue: "#1F6FE5",
  cyan: "#13A7B5",
  green: "#17A673",
  mint: "#DDF7F0",
  ice: "#EAF3FF",
  amber: "#E29B22",
  red: "#D44B54",
  line: "#D8E3EF",
  navy: "#07192D",
  navy2: "#0D2A4A",
};

const font = "Microsoft YaHei";
const titleStyle = { fontFace: font, fontSize: 48, bold: true, color: C.ink };
const subStyle = { fontFace: font, fontSize: 23, color: C.muted };
const bodyStyle = { fontFace: font, fontSize: 25, color: C.ink };
const smallStyle = { fontFace: font, fontSize: 17, color: C.muted };
const tinyStyle = { fontFace: font, fontSize: 12, color: C.quiet };

function addSlide(pres, child, background = C.paper) {
  const slide = pres.slides.add();
  slide.compose(
    layers({ name: "slide-shell", width: fill, height: fill }, [
      shape({ name: "bg", width: fill, height: fill, fill: background, line: { fill: background, width: 0 } }),
      child,
    ]),
    { frame: { left: 0, top: 0, width: W, height: H }, baseUnit: 8 },
  );
  return slide;
}

function header(title, subtitle, index) {
  return row({ name: "header", width: fill, height: hug, align: "start", gap: 22 }, [
    column({ name: "header-copy", width: fill, height: hug, gap: 10 }, [
      text(title, { name: "slide-title", width: wrap(1420), height: hug, style: titleStyle }),
      subtitle
        ? text(subtitle, { name: "slide-subtitle", width: wrap(1380), height: hug, style: subStyle })
        : rule({ name: "title-rule", width: fixed(230), stroke: C.cyan, weight: 5 }),
    ]),
    text(String(index).padStart(2, "0"), {
      name: "slide-index",
      width: fixed(80),
      height: hug,
      style: { fontFace: "Aptos Display", fontSize: 24, bold: true, color: C.cyan, alignment: "right" },
    }),
  ]);
}

function frame(title, subtitle, index, children, opts = {}) {
  return column(
    { name: "root", width: fill, height: fill, padding: { x: 84, y: 58 }, gap: opts.gap ?? 28 },
    [header(title, subtitle, index), ...children],
  );
}

function bullet(items, color = C.blue, fontSize = 25) {
  return column(
    { name: "bullet-list", width: fill, height: hug, gap: 17 },
    items.map((item, i) =>
      row({ name: `bullet-${i}`, width: fill, height: hug, gap: 14, align: "start" }, [
        shape({
          name: `dot-${i}`,
          width: fixed(10),
          height: fixed(10),
          fill: i % 2 ? C.cyan : color,
          line: { width: 0, fill: color },
          borderRadius: "rounded-full",
        }),
        text(item, { name: `bullet-text-${i}`, width: fill, height: hug, style: { ...bodyStyle, fontSize } }),
      ]),
    ),
  );
}

function tag(label, color = C.blue) {
  return panel(
    {
      name: `tag-${label}`,
      width: hug,
      height: hug,
      padding: { x: 15, y: 7 },
      fill: `${color}16`,
      line: { fill: `${color}45`, width: 1 },
      borderRadius: "rounded-full",
    },
    text(label, { name: `tag-text-${label}`, width: hug, height: hug, style: { ...smallStyle, color, bold: true } }),
  );
}

function metric(value, label, color = C.blue, size = 58) {
  return column({ name: `metric-${label}`, width: fill, height: hug, gap: 4 }, [
    text(value, {
      name: `metric-value-${label}`,
      width: fill,
      height: hug,
      style: { fontFace: "Aptos Display", fontSize: size, bold: true, color },
    }),
    text(label, { name: `metric-label-${label}`, width: fill, height: hug, style: { ...smallStyle, color: C.muted } }),
  ]);
}

function softPanel(name, child, fillColor = C.white) {
  return panel(
    {
      name,
      width: fill,
      height: fill,
      padding: { x: 30, y: 26 },
      fill: fillColor,
      line: { fill: C.line, width: 1 },
      borderRadius: 8,
    },
    child,
  );
}

function timelineStep(n, title, desc, color) {
  return row({ name: `step-${n}`, width: fill, height: hug, gap: 18, align: "center" }, [
    panel(
      {
        name: `step-num-${n}`,
        width: fixed(54),
        height: fixed(54),
        fill: color,
        line: { width: 0, fill: color },
        borderRadius: "rounded-full",
        align: "center",
        justify: "center",
      },
      text(String(n), { name: `step-num-text-${n}`, width: fill, height: hug, style: { fontFace: "Aptos Display", fontSize: 25, bold: true, color: C.white, alignment: "center" } }),
    ),
    column({ name: `step-copy-${n}`, width: fill, height: hug, gap: 4 }, [
      text(title, { name: `step-title-${n}`, width: fill, height: hug, style: { ...bodyStyle, fontSize: 26, bold: true } }),
      text(desc, { name: `step-desc-${n}`, width: fill, height: hug, style: { ...smallStyle, fontSize: 17 } }),
    ]),
  ]);
}

const pres = Presentation.create({ slideSize: { width: W, height: H } });

addSlide(
  pres,
  grid({ name: "cover", width: fill, height: fill, columns: [fr(0.9), fr(1.1)], rows: [fr(1)], padding: { x: 86, y: 72 }, columnGap: 58 }, [
    column({ name: "cover-type", width: fill, height: fill, gap: 26, justify: "center" }, [
      text("NeuroLite-YOLO", { name: "cover-title", width: fill, height: hug, style: { fontFace: "Aptos Display", fontSize: 96, bold: true, color: C.white } }),
      text("基于动态倒残差和协同注意力的轻量级脑肿瘤检测网络", { name: "cover-cn-title", width: wrap(760), height: hug, style: { ...titleStyle, fontSize: 39, color: "#E8F6FF" } }),
      rule({ name: "cover-rule", width: fixed(300), stroke: C.cyan, weight: 7 }),
      text("毕业论文答辩汇报", { name: "cover-subtitle", width: hug, height: hug, style: { ...subStyle, color: "#BBD2E8", fontSize: 25 } }),
      row({ name: "cover-metrics", width: fill, height: hug, gap: 32 }, [
        metric("1.896M", "参数量", C.cyan, 42),
        metric("4.393G", "GFLOPs", C.green, 42),
        metric("0.908", "mAP50", "#7DD3FC", 42),
      ]),
    ]),
    panel(
      {
        name: "cover-image-stage",
        width: fill,
        height: fill,
        padding: { x: 26, y: 26 },
        fill: "#08233F",
        line: { fill: "#174467", width: 1 },
        borderRadius: 8,
      },
      image({ name: "cover-heatmap", path: `${media}/image9.jpeg`, width: fill, height: fill, fit: "contain", alt: "脑肿瘤检测热力图对比" }),
    ),
  ]),
  C.navy,
);

addSlide(
  pres,
  frame("研究问题：临床可用的模型，不能只追求大而准", "脑肿瘤 MRI 检测需要同时满足精度、速度、部署成本与可解释性。", 2, [
    grid({ name: "problem-grid", width: fill, height: grow(1), columns: [fr(0.95), fr(1.05)], columnGap: 52, alignItems: "center" }, [
      column({ name: "problem-left", width: fill, height: hug, gap: 26 }, [
        text("核心矛盾", { name: "large-claim", width: fill, height: hug, style: { ...titleStyle, fontSize: 68, color: C.blue } }),
        text("高精度模型往往参数量大、GFLOPs 高；而基层医院、边缘设备与实时辅助诊断更需要轻量、稳定、可部署。", { name: "claim-body", width: wrap(760), height: hug, style: { ...bodyStyle, fontSize: 31, color: C.ink } }),
      ]),
      grid({ name: "problem-cards", width: fill, height: fixed(600), columns: [fr(1), fr(1)], rows: [fr(1), fr(1)], columnGap: 24, rowGap: 24 }, [
        softPanel("pain-1", column({ width: fill, height: hug, gap: 12 }, [tag("临床痛点", C.red), text("人工阅片耗时，微小病灶和模糊边界容易漏检。", { width: fill, height: hug, style: bodyStyle })]), "#FFF7F7"),
        softPanel("pain-2", column({ width: fill, height: hug, gap: 12 }, [tag("部署瓶颈", C.amber), text("大模型需要高算力 GPU，难以落地到资源受限场景。", { width: fill, height: hug, style: bodyStyle })]), "#FFF9EC"),
        softPanel("pain-3", column({ width: fill, height: hug, gap: 12 }, [tag("检测挑战", C.blue), text("脑肿瘤形态不规则、类别差异大，对特征表达要求高。", { width: fill, height: hug, style: bodyStyle })]), C.ice),
        softPanel("pain-4", column({ width: fill, height: hug, gap: 12 }, [tag("本文目标", C.green), text("在轻量化前提下保持竞争性检测精度与定位能力。", { width: fill, height: hug, style: bodyStyle })]), C.mint),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("研究思路：把“轻量化”设计成一个协同系统", "不是简单堆模块，而是围绕主干、颈部、注意力与上采样重构信息流。", 3, [
    grid({ name: "method-arc", width: fill, height: grow(1), columns: [fr(0.88), fr(1.12)], columnGap: 58, alignItems: "center" }, [
      column({ name: "method-metrics", width: fill, height: hug, gap: 24 }, [
        metric("YOLOv8n", "基线框架", C.blue, 54),
        metric("NeuroLite", "轻量化改进目标", C.cyan, 54),
        metric("精度 + 效率", "答辩主线", C.green, 54),
      ]),
      column({ name: "method-steps", width: fill, height: hug, gap: 22 }, [
        timelineStep(1, "EIRB 替换主干瓶颈", "降低大空间特征图阶段的冗余逐点卷积开销。", C.blue),
        timelineStep(2, "SIBM + CF-Neck 精简颈部", "减少特征融合路径中的卷积层与通道冗余。", C.cyan),
        timelineStep(3, "SCSA 强化病灶特征", "先做多语义空间注意力，再做通道自注意力校准。", C.green),
        timelineStep(4, "DySample 保留定位细节", "用学习采样偏移替代昂贵的动态卷积核生成。", C.amber),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("整体架构：轻量主干、条件融合颈部与三尺度检测头", "输入 640x640 MRI 图像，输出小/中/大尺度的脑肿瘤检测结果。", 4, [
    grid({ name: "arch-grid", width: fill, height: grow(1), columns: [fr(1.32), fr(0.68)], columnGap: 44, alignItems: "center" }, [
      image({ name: "architecture", path: `${media}/image1.png`, width: fill, height: fill, fit: "contain", alt: "NeuroLite-YOLO 整体架构图" }),
      column({ name: "arch-copy", width: fill, height: hug, gap: 14 }, [
        tag("Backbone", C.blue),
        bullet(["STEM 初始下采样", "EIRB 提取 P3/P4/P5 多尺度特征", "SCSA 与 SPPF 增强深层语义"], C.blue, 21),
        tag("Neck / Head", C.green),
        bullet(["SIBM 精简特征聚合", "CF-Neck 跳过冗余卷积", "三尺度检测头完成分类与回归"], C.green, 21),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("改进一：高效倒残差瓶颈 EIRB", "当扩展比为 1 且通道条件满足时，省略冗余逐点扩展卷积，同时保留残差信息流。", 5, [
    grid({ name: "eirb-grid", width: fill, height: grow(1), columns: [fr(1.08), fr(0.92)], columnGap: 54, alignItems: "center" }, [
      image({ name: "eirb-image2", path: `${media}/image2.jpeg`, width: fill, height: fill, fit: "contain", alt: "经典瓶颈、标准倒残差瓶颈与高效倒残差瓶颈对比" }),
      column({ name: "eirb-copy", width: fill, height: hug, gap: 26 }, [
        text("设计收益", { name: "eirb-claim", width: fill, height: hug, style: { ...titleStyle, fontSize: 38, color: C.blue } }),
        bullet(["保留倒残差的“扩展-处理-投影”表达优势。", "在低冗余条件下跳过不必要的 1x1 卷积。", "残差连接保证训练稳定与特征复用。"], C.blue),
        text("答辩时可强调：EIRB 不是单纯压缩通道，而是针对瓶颈内部信息流做条件化简。", { name: "eirb-note", width: wrap(720), height: hug, style: { ...subStyle, fontSize: 22, color: C.green } }),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("改进二：SIBM 与 CF-Neck 让颈部继续“瘦身”", "如果只改主干，颈部的多尺度融合仍可能成为新的计算瓶颈。", 6, [
    grid({ name: "neck-grid", width: fill, height: grow(1), columns: [fr(0.92), fr(1.08)], columnGap: 44, alignItems: "center" }, [
      column({ name: "neck-images", width: fill, height: fill, gap: 18 }, [
        image({ name: "sibm", path: `${media}/image4.jpeg`, width: fill, height: fixed(350), fit: "contain", alt: "堆叠倒瓶颈模块" }),
        image({ name: "cfneck", path: `${media}/image5.png`, width: fill, height: fixed(350), fit: "contain", alt: "条件融合颈部模块" }),
      ]),
      column({ name: "neck-copy", width: fill, height: hug, gap: 16 }, [
        row({ width: fill, height: hug, gap: 14 }, [tag("SIBM", C.cyan), text("用三个轻量倒残差瓶颈替代复杂 C2f，减少卷积层与通道冗余。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 23 } })]),
        row({ width: fill, height: hug, gap: 14 }, [tag("CF-Neck", C.blue), text("通道条件匹配时，跳过初始 1x1 卷积。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 23 } })]),
        row({ width: fill, height: hug, gap: 14 }, [tag("结果", C.green), text("多尺度信息仍能聚合，融合路径更短、延迟更低。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 23 } })]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("改进三：SCSA 与 DySample 补回轻量化带来的表达风险", "轻量化可能削弱病灶辨别与边界定位，因此需要低成本的特征增强。", 7, [
    grid({ name: "attention-grid", width: fill, height: grow(1), columns: [fr(1), fr(1)], columnGap: 48, alignItems: "center" }, [
      column({ name: "scsa-part", width: fill, height: fill, gap: 18 }, [
        image({ name: "scsa", path: `${media}/image6.png`, width: fill, height: fixed(520), fit: "contain", alt: "空间与通道协同注意力模块" }),
        row({ width: fill, height: hug, gap: 14 }, [tag("SCSA", C.green), text("空间注意力先定位“哪里重要”，通道注意力再校准“什么重要”。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 23 } })]),
      ]),
      column({ name: "dysample-part", width: fill, height: fill, gap: 18 }, [
        image({ name: "dysample", path: `${media}/image8.png`, width: fill, height: fixed(520), fit: "contain", alt: "动态上采样模块" }),
        row({ width: fill, height: hug, gap: 14 }, [tag("DySample", C.amber), text("学习采样偏移，避免动态卷积核生成的高开销，保留定位细节。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 23 } })]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("实验设置：公开数据集 + 统一训练配置", "评价重点同时覆盖检测性能与计算成本。", 8, [
    grid({ name: "experiment-grid", width: fill, height: grow(1), columns: [fr(1.05), fr(0.95)], columnGap: 50, alignItems: "center" }, [
      column({ name: "dataset", width: fill, height: hug, gap: 20 }, [
        text("Medical Image Dataset - Brain Tumor Detection", { name: "dataset-title", width: fill, height: hug, style: { ...titleStyle, fontSize: 38, color: C.blue } }),
        grid({ name: "dataset-metrics", width: fill, height: fixed(250), columns: [fr(1), fr(1)], rows: [fr(1), fr(1)], columnGap: 20, rowGap: 18 }, [
          metric("3903", "MRI 样本", C.blue, 48),
          metric("4", "类别", C.cyan, 48),
          metric("640x640", "输入分辨率", C.green, 44),
          metric("100", "训练 epoch", C.amber, 48),
        ]),
      ]),
      column({ name: "training", width: fill, height: hug, gap: 15 }, [
        tag("数据类别", C.blue),
        bullet(["胶质瘤 1427", "脑膜瘤 707", "垂体瘤 930", "健康对照 839"], C.blue, 22),
        tag("训练环境", C.green),
        bullet(["RTX 3060 12GB / Windows 11", "PyTorch 2.5.0 / CUDA 12.5", "SGD, batch size 16, 初始学习率 0.01"], C.green, 22),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("对比实验：以最低复杂度保持有竞争力的精度", "NeuroLite-YOLO 的优势不是单点最高 mAP，而是精度与效率的综合平衡。", 9, [
    grid({ name: "comparison-grid", width: fill, height: grow(1), columns: [fr(1.16), fr(0.84)], columnGap: 44, alignItems: "center" }, [
      chart({
        name: "comparison-chart",
        chartType: "bar",
        width: fill,
        height: fill,
        config: {
          title: "参数量与计算量对比",
          categories: ["YOLOv11n", "YOLOv12n", "Ours", "YOLOv11s", "PK-YOLO"],
          series: [
            { name: "Params(M)", values: [2.59, 2.52, 1.896, 9.428, 109.433] },
            { name: "GFLOPs", values: [6.443, 5.891, 4.393, 21.553, 337.6] },
          ],
        },
      }),
      column({ name: "comparison-copy", width: fill, height: hug, gap: 20 }, [
        metric("1.896M", "全表最低参数量", C.blue, 50),
        metric("4.393G", "全表最低 GFLOPs", C.cyan, 50),
        metric("0.908", "mAP50", C.green, 50),
        text("相比 YOLOv11s，精度接近，但参数量和计算量约为其五分之一。", { name: "comparison-note", width: fill, height: hug, style: { ...bodyStyle, fontSize: 24, bold: true } }),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("消融实验：模块贡献路径清晰", "逐步加入轻量主干、SCSA 与 DySample，验证各模块不是孤立拼接。", 10, [
    grid({ name: "ablation-grid", width: fill, height: grow(1), columns: [fr(1.16), fr(0.84)], columnGap: 48, alignItems: "center" }, [
      chart({
        name: "ablation-chart",
        chartType: "bar",
        width: fill,
        height: fill,
        config: {
          title: "消融实验核心指标",
          categories: ["Baseline", "+Light", "+SCSA", "+DySample"],
          series: [
            { name: "Precision", values: [0.84635, 0.8975, 0.91583, 0.90712] },
            { name: "Recall", values: [0.82367, 0.86355, 0.85992, 0.87342] },
            { name: "mAP50", values: [0.87698, 0.91444, 0.92748, 0.92495] },
          ],
        },
      }),
      column({ name: "ablation-copy", width: fill, height: hug, gap: 22 }, [
        row({ width: fill, height: hug, gap: 14 }, [tag("+Light", C.blue), text("mAP50 从 0.877 提升到 0.914。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [tag("+SCSA", C.green), text("Precision 达 0.916，说明病灶特征聚焦有效。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [tag("+DySample", C.amber), text("Recall 达 0.873，说明定位与检出更稳定。", { width: fill, height: hug, style: bodyStyle })]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("可视化验证：热力图更集中，背景误激活更少", "Eigen-CAM 结果用于解释模型是否真正关注病灶区域。", 11, [
    grid({ name: "heatmap-grid", width: fill, height: grow(1), columns: [fr(1.25), fr(0.75)], columnGap: 42, alignItems: "center" }, [
      image({ name: "heatmap", path: `${media}/image9.jpeg`, width: fill, height: fill, fit: "contain", alt: "不同模型在脑肿瘤 MRI 上的热力图对比" }),
      column({ name: "heatmap-copy", width: fill, height: hug, gap: 14 }, [
        text("答辩解读", { name: "heatmap-claim", width: fill, height: hug, style: { ...titleStyle, fontSize: 36, color: C.blue } }),
        bullet(["健康样本中误激活更少。", "肿瘤样本中注意力更贴近病灶。", "轻量化后仍保留有效判别能力。"], C.blue, 22),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("系统实现：从模型指标走向可演示闭环", "论文同步实现了基于 Gradio 的脑肿瘤检测可视化系统。", 12, [
    grid({ name: "system-grid", width: fill, height: grow(1), columns: [fr(1.24), fr(0.76)], columnGap: 48, alignItems: "center" }, [
      image({ name: "system-ui", path: `${media}/image10.png`, width: fill, height: fill, fit: "contain", alt: "脑肿瘤检测可视化系统界面" }),
      column({ name: "system-copy", width: fill, height: hug, gap: 22 }, [
        tag("输入", C.blue),
        bullet(["上传 MRI 图像", "设置置信度阈值与 IoU 阈值"], C.blue, 23),
        tag("输出", C.green),
        bullet(["检测框、类别、置信度", "可视化结果与文本报告"], C.green, 23),
        tag("价值", C.cyan),
        text("把算法验证转化为可交互演示，增强工程完整性与答辩说服力。", { name: "system-value", width: fill, height: hug, style: { ...bodyStyle, fontSize: 24, bold: true } }),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  frame("创新点总结：轻量、聚焦、可部署", "三条创新线共同服务于同一个目标：资源受限环境中的可靠脑肿瘤检测。", 13, [
    grid({ name: "summary-grid", width: fill, height: grow(1), columns: [fr(1), fr(1), fr(1)], columnGap: 34, alignItems: "center" }, [
      softPanel("summary-1", column({ width: fill, height: hug, gap: 18 }, [tag("结构轻量化", C.blue), text("EIRB、SIBM 与 CF-Neck 共同减少冗余卷积和特征融合开销。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 28, bold: true } }), metric("1.896M", "参数量", C.blue, 50)]), C.ice),
      softPanel("summary-2", column({ width: fill, height: hug, gap: 18 }, [tag("特征增强", C.green), text("SCSA 在空间与通道维度建立协同注意力，提升病灶特征辨别力。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 28, bold: true } }), metric("0.916", "最高 Precision", C.green, 50)]), C.mint),
      softPanel("summary-3", column({ width: fill, height: hug, gap: 18 }, [tag("定位优化", C.amber), text("DySample 以学习采样偏移保留空间细节，兼顾召回与低开销。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 28, bold: true } }), metric("0.873", "最高 Recall", C.amber, 50)]), "#FFF8EA"),
    ]),
  ]),
);

addSlide(
  pres,
  frame("结论与展望", "NeuroLite-YOLO 在轻量化、检测精度和工程展示之间取得了较好平衡。", 14, [
    grid({ name: "conclusion-grid", width: fill, height: grow(1), columns: [fr(1), fr(1)], columnGap: 58, alignItems: "center" }, [
      column({ name: "conclusion-left", width: fill, height: hug, gap: 22 }, [
        text("主要结论", { name: "conclusion-title", width: fill, height: hug, style: { ...titleStyle, fontSize: 40, color: C.blue } }),
        bullet(["参数量 1.896M、GFLOPs 4.393，具备轻量部署潜力。", "mAP50 达 0.908，接近更大规模模型的检测精度。", "热力图和系统演示验证了可解释性与工程完整性。"], C.blue),
      ]),
      column({ name: "future-right", width: fill, height: hug, gap: 22 }, [
        text("未来工作", { name: "future-title", width: fill, height: hug, style: { ...titleStyle, fontSize: 40, color: C.green } }),
        bullet(["引入多中心、多模态临床数据验证泛化能力。", "进一步优化推理延迟与边缘设备部署流程。", "探索急诊筛查、术中导航等真实临床辅助场景。"], C.green),
      ]),
    ]),
  ]),
);

const imageAssets = pres.images.items
  .map((asset) => asset.toProto())
  .filter((asset) => asset.uri)
  .map((asset) => ({
    assetId: asset.id,
    data: readFileSync(asset.uri),
    contentType: asset.contentType,
  }));
pres.hydrateImageAssets(imageAssets);

const pptx = await PresentationFile.exportPptx(pres);
await pptx.save(out);
mkdirSync(previewDir, { recursive: true });
for (let i = 0; i < pres.slides.count; i += 1) {
  const slide = pres.slides.getItem(i);
  const png = await slide.export({ format: "png", width: 1920, height: 1080 });
  writeFileSync(`${previewDir}/slide-${String(i + 1).padStart(2, "0")}.png`, Buffer.from(await png.arrayBuffer()));
}
console.log(out);

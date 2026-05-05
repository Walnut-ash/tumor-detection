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
  auto,
} from "@oai/artifact-tool";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const W = 1920;
const H = 1080;
const media = "scratch/assets";
const out = "output/output.pptx";

const C = {
  ink: "#17202A",
  muted: "#5A6678",
  quiet: "#8A95A6",
  paper: "#F6F8FA",
  white: "#FFFFFF",
  blue: "#1C6DD0",
  cyan: "#3CB6B6",
  green: "#38A169",
  amber: "#E69F2E",
  red: "#D94F4F",
  line: "#DDE5EF",
  deep: "#0F2847",
};

const titleStyle = { fontFace: "Microsoft YaHei", fontSize: 48, bold: true, color: C.ink };
const subStyle = { fontFace: "Microsoft YaHei", fontSize: 24, color: C.muted };
const bodyStyle = { fontFace: "Microsoft YaHei", fontSize: 25, color: C.ink };
const smallStyle = { fontFace: "Microsoft YaHei", fontSize: 17, color: C.muted };
const tinyStyle = { fontFace: "Microsoft YaHei", fontSize: 13, color: C.quiet };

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

function slideFrame(title, subtitle, children, opts = {}) {
  return column(
    { name: "root", width: fill, height: fill, padding: { x: 88, y: 58 }, gap: opts.gap ?? 24 },
    [
      column({ name: "title-stack", width: fill, height: hug, gap: 10 }, [
        text(title, { name: "slide-title", width: wrap(1500), height: hug, style: titleStyle }),
        subtitle
          ? text(subtitle, { name: "subtitle", width: wrap(1320), height: hug, style: subStyle })
          : rule({ name: "title-rule", width: fixed(210), stroke: C.blue, weight: 5 }),
      ]),
      ...children,
    ],
  );
}

function pill(label, color = C.blue) {
  return panel(
    {
      name: `pill-${label}`,
      width: hug,
      height: hug,
      padding: { x: 18, y: 8 },
      fill: `${color}18`,
      line: { fill: `${color}55`, width: 1 },
      borderRadius: "rounded-full",
    },
    text(label, { width: hug, height: hug, style: { ...smallStyle, color, bold: true } }),
  );
}

function metric(value, label, color = C.blue) {
  return column({ name: `metric-${label}`, width: fill, height: hug, gap: 4, align: "center" }, [
    text(value, { width: fill, height: hug, style: { fontFace: "Aptos Display", fontSize: 62, bold: true, color } }),
    text(label, { width: fill, height: hug, style: { ...smallStyle, color: C.muted } }),
  ]);
}

function openBullets(items) {
  return column(
    { name: "open-bullets", width: fill, height: hug, gap: 18 },
    items.map((item, i) =>
      row({ name: `bullet-${i}`, width: fill, height: hug, gap: 16, align: "start" }, [
        shape({ width: fixed(10), height: fixed(10), fill: i % 2 ? C.cyan : C.blue, line: { width: 0, fill: C.blue }, borderRadius: "rounded-full" }),
        text(item, { width: fill, height: hug, style: bodyStyle }),
      ]),
    ),
  );
}

const pres = Presentation.create({ slideSize: { width: W, height: H } });

addSlide(
  pres,
  grid(
    { name: "cover", width: fill, height: fill, columns: [fr(1.08), fr(0.92)], rows: [fr(1)], padding: { x: 92, y: 76 }, columnGap: 64 },
    [
      column({ name: "cover-type", width: fill, height: fill, justify: "center", gap: 28 }, [
        text("NeuroLite-YOLO", { width: fill, height: hug, style: { fontFace: "Aptos Display", fontSize: 104, bold: true, color: C.deep } }),
        text("基于动态倒残差与协同注意力的轻量级脑肿瘤检测网络", {
          width: wrap(860),
          height: hug,
          style: { fontFace: "Microsoft YaHei", fontSize: 40, bold: true, color: C.ink },
        }),
        rule({ width: fixed(260), stroke: C.cyan, weight: 6 }),
        text("毕业答辩汇报", { width: hug, height: hug, style: { ...subStyle, color: C.muted } }),
      ]),
      image({ name: "cover-mri", path: `${media}/image9.jpeg`, width: fill, height: fill, fit: "contain", alt: "脑肿瘤检测热力图对比" }),
    ],
  ),
  "#F3F7FB",
);

addSlide(
  pres,
  slideFrame("为什么要做轻量级脑肿瘤检测", "目标不是只追求最高精度，而是在受限硬件上稳定、快速、可解释地完成辅助检测。", [
    grid({ width: fill, height: grow(1), columns: [fr(1), fr(1), fr(1)], columnGap: 38, alignItems: "center" }, [
      column({ width: fill, height: hug, gap: 18 }, [
        text("临床痛点", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 34, bold: true, color: C.blue } }),
        openBullets(["MRI 阅片依赖经验，细小病灶和边界模糊容易漏检。", "基层和边缘设备算力有限，大模型部署成本高。"]),
      ]),
      column({ width: fill, height: hug, gap: 18 }, [
        text("模型矛盾", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 34, bold: true, color: C.amber } }),
        openBullets(["参数量与 GFLOPs 上升会拖慢推理。", "过度轻量化又可能损失病灶特征表达。"]),
      ]),
      column({ width: fill, height: hug, gap: 18 }, [
        text("本文切入点", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 34, bold: true, color: C.green } }),
        openBullets(["从 YOLOv8n 出发，重构主干与颈部。", "用注意力和动态上采样补回定位能力。"]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("研究目标与三项贡献", "把“更轻”与“更准”放在同一个设计里，而不是做简单模块堆叠。", [
    grid({ width: fill, height: grow(1), columns: [fr(0.9), fr(1.1)], columnGap: 56, alignItems: "center" }, [
      column({ width: fill, height: hug, gap: 18 }, [
        metric("1.896M", "参数量", C.blue),
        metric("4.393G", "计算量 GFLOPs", C.cyan),
        metric("0.908", "mAP50", C.green),
      ]),
      column({ width: fill, height: hug, gap: 22 }, [
        row({ width: fill, height: hug, gap: 14 }, [pill("贡献 1", C.blue), text("EIRB 替代经典瓶颈，降低主干计算开销。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [pill("贡献 2", C.cyan), text("SIBM + CF-Neck 精简特征融合路径。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [pill("贡献 3", C.green), text("SCSA 与 DySample 提升病灶聚焦和边界定位。", { width: fill, height: hug, style: bodyStyle })]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("整体架构：轻量化主干 + 条件融合颈部 + 多尺度检测", "P3/P4/P5 多尺度特征进入检测头；SCSA 强化深层语义，DySample 保留上采样细节。", [
    grid({ width: fill, height: grow(1), columns: [fr(1.25), fr(0.75)], columnGap: 48, alignItems: "center" }, [
      image({ name: "architecture", path: `${media}/image1.png`, width: fill, height: fill, fit: "contain", alt: "NeuroLite-YOLO整体架构" }),
      column({ width: fill, height: hug, gap: 20 }, [
        openBullets(["输入 640x640 MRI 图像，经 STEM 下采样。", "EIRB 负责主干特征提取，生成 P3/P4/P5。", "颈部用 SIBM 和 CF-Neck 做轻量特征聚合。", "检测头输出小、中、大尺度病灶检测结果。"]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("结构改进一：高效倒残差瓶颈 EIRB", "关键观察：当扩展比为 1 时，初始逐点扩展卷积可能成为冗余计算。", [
    grid({ width: fill, height: grow(1), columns: [fr(1), fr(0.9)], columnGap: 52, alignItems: "center" }, [
      image({ name: "eirb", path: `${media}/image2.jpeg`, width: fill, height: fill, fit: "contain", alt: "高效倒残差瓶颈结构比较" }),
      column({ width: fill, height: hug, gap: 22 }, [
        text("设计逻辑", { width: fill, height: hug, style: { ...titleStyle, fontSize: 34, color: C.blue } }),
        openBullets(["保留“扩展-处理-投影”的表达优势。", "在输入输出通道满足条件时跳过冗余逐点卷积。", "残差连接保持信息流与训练稳定性。"]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("结构改进二：SIBM 与 CF-Neck", "主干轻量化之后，颈部也必须减少冗余路径，否则整体收益会被特征融合抵消。", [
    grid({ width: fill, height: grow(1), columns: [fr(0.95), fr(1.05)], columnGap: 44, alignItems: "center" }, [
      column({ width: fill, height: fill, gap: 18 }, [
        image({ name: "sibm", path: `${media}/image4.jpeg`, width: fill, height: fixed(365), fit: "contain", alt: "堆叠倒瓶颈模块" }),
        image({ name: "cfneck", path: `${media}/image5.png`, width: fill, height: fixed(365), fit: "contain", alt: "条件融合颈部" }),
      ]),
      column({ width: fill, height: hug, gap: 24 }, [
        row({ width: fill, height: hug, gap: 14 }, [pill("SIBM", C.cyan), text("用三个轻量倒残差瓶颈替代复杂 C2f，减少卷积层与通道冗余。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [pill("CF-Neck", C.blue), text("根据通道匹配条件绕过不必要的 1x1 卷积，提高多尺度融合效率。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [pill("收益", C.green), text("让特征融合继续服务于轻量化，而不是成为新的计算瓶颈。", { width: fill, height: hug, style: bodyStyle })]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("结构改进三：SCSA 与 DySample", "轻量化削弱表达能力的风险，由注意力和动态采样共同补偿。", [
    grid({ width: fill, height: grow(1), columns: [fr(1), fr(1)], columnGap: 50, alignItems: "center" }, [
      column({ width: fill, height: fill, gap: 18 }, [
        image({ name: "scsa", path: `${media}/image6.png`, width: fill, height: fixed(400), fit: "contain", alt: "空间与通道协同注意力" }),
        text("SCSA：SMSA 关注空间位置，PCSA 关注通道语义，两者串联增强病灶特征。", { width: fill, height: hug, style: smallStyle }),
      ]),
      column({ width: fill, height: fill, gap: 18 }, [
        image({ name: "dysample", path: `${media}/image8.png`, width: fill, height: fixed(400), fit: "contain", alt: "动态上采样模块" }),
        text("DySample：不生成复杂动态卷积核，而是学习采样偏移，保留边界细节并降低开销。", { width: fill, height: hug, style: smallStyle }),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("实验设计：统一平台、公开数据、标准指标", "答辩时这页用来说明结果可信度：数据、训练设置、评价指标都要讲清楚。", [
    grid({ width: fill, height: grow(1), columns: [fr(1), fr(1), fr(1)], columnGap: 34, alignItems: "center" }, [
      column({ width: fill, height: hug, gap: 16 }, [
        text("数据集", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 34, bold: true, color: C.blue } }),
        openBullets(["Kaggle 脑肿瘤 MRI 数据集", "共 3,903 张样本", "胶质瘤、脑膜瘤、垂体瘤、健康对照"]),
      ]),
      column({ width: fill, height: hug, gap: 16 }, [
        text("训练设置", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 34, bold: true, color: C.cyan } }),
        openBullets(["输入尺寸 640x640", "SGD 优化器，100 epoch", "RTX 3060 12GB，PyTorch + CUDA"]),
      ]),
      column({ width: fill, height: hug, gap: 16 }, [
        text("评价指标", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 34, bold: true, color: C.green } }),
        openBullets(["Precision / Recall", "mAP50", "mAP50-95", "参数量与 GFLOPs"]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("对比实验：最低复杂度下保持竞争力", "NeuroLite-YOLO 的优势在“精度-效率平衡”，不是单点追求最高 mAP。", [
    grid({ width: fill, height: grow(1), columns: [fr(1.05), fr(0.95)], columnGap: 46, alignItems: "center" }, [
      chart({
        name: "comparison-chart",
        chartType: "bar",
        width: fill,
        height: fill,
        config: {
          title: "参数量与 GFLOPs 对比",
          categories: ["YOLOv11n", "YOLOv12n", "Ours", "YOLOv11s", "PK-YOLO"],
          series: [
            { name: "Params(M)", values: [2.59, 2.52, 1.896, 9.428, 109.433] },
            { name: "GFLOPs", values: [6.443, 5.891, 4.393, 21.553, 337.6] },
          ],
        },
      }),
      column({ width: fill, height: hug, gap: 20 }, [
        metric("73.2%", "参数量约为 YOLOv11n 的比例", C.blue),
        metric("0.908", "mAP50", C.green),
        text("结论：相比同级轻量模型，本文模型更轻；相比高精度大模型，计算成本显著降低。", { width: fill, height: hug, style: { ...bodyStyle, fontSize: 28, bold: true } }),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("消融实验：各模块的增益路径", "从 Baseline 到轻量主干，再到 SCSA 与 DySample，验证模块不是孤立拼接。", [
    grid({ width: fill, height: grow(1), columns: [fr(1.2), fr(0.8)], columnGap: 48, alignItems: "center" }, [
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
      column({ width: fill, height: hug, gap: 20 }, [
        row({ width: fill, height: hug, gap: 14 }, [pill("+Light", C.blue), text("mAP50 从 0.877 提升到 0.914。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [pill("+SCSA", C.green), text("Precision 与 mAP50 继续提升，说明特征聚焦有效。", { width: fill, height: hug, style: bodyStyle })]),
        row({ width: fill, height: hug, gap: 14 }, [pill("+DySample", C.amber), text("Recall 提升到 0.873，说明定位与召回更稳。", { width: fill, height: hug, style: bodyStyle })]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("可视化分析：模型更聚焦病灶，误激活更少", "Eigen-CAM 热力图验证：NeuroLite-YOLO 在病灶定位、背景抑制和假阳性控制上更稳定。", [
    grid({ width: fill, height: grow(1), columns: [fr(1.2), fr(0.8)], columnGap: 46, alignItems: "center" }, [
      image({ name: "heatmap", path: `${media}/image9.jpeg`, width: fill, height: fill, fit: "contain", alt: "Eigen-CAM热力图对比" }),
      openBullets(["健康样本：热图更干净，虚假激活少。", "胶质瘤和脑膜瘤：注意力集中于病灶区域。", "垂体瘤案例：对比模型出现假阳性，本文模型更接近真实病灶。"]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("系统实现：从训练模型到可交互演示闭环", "论文不仅停在算法指标，也实现了 Gradio 可视化检测系统。", [
    grid({ width: fill, height: grow(1), columns: [fr(1.15), fr(0.85)], columnGap: 48, alignItems: "center" }, [
      image({ name: "system-ui", path: `${media}/image10.png`, width: fill, height: fill, fit: "contain", alt: "Gradio可视化检测系统界面" }),
      column({ width: fill, height: hug, gap: 22 }, [
        openBullets(["支持上传 MRI 图像或批量推理样例。", "可调置信度阈值与 IoU 阈值。", "输出检测框、类别、置信度和文本报告。", "关键实现位于 app.py 与 demo_inference.py。"]),
      ]),
    ]),
  ]),
);

addSlide(
  pres,
  slideFrame("结论与未来工作", "一句话总结：NeuroLite-YOLO 在轻量化、检测精度和工程可展示性之间取得了较好平衡。", [
    grid({ width: fill, height: grow(1), columns: [fr(1), fr(1)], columnGap: 58, alignItems: "center" }, [
      column({ width: fill, height: hug, gap: 22 }, [
        text("主要结论", { width: fill, height: hug, style: { ...titleStyle, fontSize: 36, color: C.blue } }),
        openBullets(["参数量 1.896M，GFLOPs 4.393，适合资源受限部署。", "mAP50 达 0.908，性能接近更大规模模型。", "热力图与系统展示验证了可解释性和工程闭环。"]),
      ]),
      column({ width: fill, height: hug, gap: 22 }, [
        text("未来方向", { width: fill, height: hug, style: { ...titleStyle, fontSize: 36, color: C.green } }),
        openBullets(["引入多中心、多模态临床数据验证泛化能力。", "继续优化推理延迟与边缘设备部署。", "探索急诊筛查、术中导航等真实应用场景。"]),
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
mkdirSync("scratch/previews", { recursive: true });
for (let i = 0; i < pres.slides.count; i += 1) {
  const slide = pres.slides.getItem(i);
  const png = await slide.export({ format: "png", width: 1920, height: 1080 });
  writeFileSync(`scratch/previews/slide-${String(i + 1).padStart(2, "0")}.png`, Buffer.from(await png.arrayBuffer()));
}
console.log(out);

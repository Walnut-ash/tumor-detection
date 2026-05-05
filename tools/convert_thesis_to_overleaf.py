from pathlib import Path
import re
import shutil
import zipfile


ROOT = Path(r"D:\ultralytics-main")
WORK = ROOT / "论文_latex_overleaf"
TEMPLATE_DIR = ROOT / "汕大letax模板" / "汕大letax模板" / "latex"
BODY = WORK / "pandoc_body.tex"
OUT = WORK / "overleaf_project"


def clean_body(text: str) -> str:
    text = text.replace("\r\n", "\n")

    # Drop the converted cover/abstract region and rebuild it with the thesis template.
    start = text.find(r"\textbf{1. 概述}")
    refs = text.find(r"\textbf{参考文献}")
    if start == -1 or refs == -1:
        raise RuntimeError("Could not find expected thesis body markers.")

    body = text[start:refs].strip()
    references = text[refs + len(r"\textbf{参考文献}") :].strip()
    body = body.replace(r"\textbf{1. 概述}", r"\textbf{1. 绪论}", 1)

    body = body.replace(r"\hypertarget{e.ux6027ux80fdux8bc4ux4ef7ux6307ux6807}{%", "")
    body = body.replace(r"\subsubsection{E.性能评价指标}\label{e.ux6027ux80fdux8bc4ux4ef7ux6307ux6807}}", r"\paragraph{E.性能评价指标}")

    def heading(match: re.Match) -> str:
        num = match.group(1)
        title = match.group(2).strip()
        depth = num.count(".") + 1
        title = re.sub(r"^\s*", "", title)
        title = re.sub(r"\s*$", "", title)
        if depth == 1:
            return rf"\section{{{title}}}"
        if depth == 2:
            return rf"\subsection{{{title}}}"
        if depth == 3:
            return rf"\subsubsection{{{title}}}"
        return rf"\paragraph{{{title}}}"

    body = re.sub(r"(?m)^\s*\\textbf\{([1-6](?:\.\d+)*)\.?\s*([^{}\n]+?)\}$", heading, body)
    body = body.replace(r"\section{系统设计与实现}", r"\section{系统设计与实现}")
    body = re.sub(r"\s*\\textbf\{系统设计与实现\}", lambda _: r"\section{系统设计与实现}", body)
    body = body.replace("\\begin{enumerate}\n\\def\\labelenumi{\\arabic{enumi}.}\n\\setcounter{enumi}{4}\n\\item\\section{系统设计与实现}", "\\section{系统设计与实现}")
    body = body.replace("\n\\end{enumerate}\n\n\\begin{quote}", "\n\n\\begin{quote}")

    # Overleaf needs project-relative media paths.
    body = re.sub(
        r"\\includegraphics\[[^\]]*\]\{D:/ultralytics-main/论文_latex_overleaf/images/media/([^}]+)\}",
        r"\\begin{center}\n\\includegraphics[width=0.88\\textwidth]{images/media/\1}\n\\end{center}",
        body,
    )

    # Use conventional LaTeX captions where Word conversion left caption text as paragraphs.
    captions = {
        "图1. 整体架构": r"\captionof{figure}{整体架构}",
        "图2. 高效倒残差瓶颈结构": r"\captionof{figure}{高效倒残差瓶颈结构}",
        "图3. 改进型瓶颈结构": r"\captionof{figure}{改进型瓶颈结构}",
        "图4. 堆叠倒瓶颈模块": r"\captionof{figure}{堆叠倒瓶颈模块}",
        "图5. 条件融合颈部模块": r"\captionof{figure}{条件融合颈部模块}",
        "图6. 空间与通道协同注意力": r"\captionof{figure}{空间与通道协同注意力}",
        "图7. 动态上采样模块": r"\captionof{figure}{动态上采样模块}",
        "图8. 热力图对比图": r"\captionof{figure}{热力图对比图}",
        "表 1 模型对比实验": r"\captionof{table}{模型对比实验}",
    }
    for old, new in captions.items():
        body = body.replace(old, new)

    # Repair formula conversions that Word/Pandoc represented as plain Unicode/math fragments.
    body = re.sub(
        r"\\\[Y = \\left\\\{ \\begin\{matrix\}.*?\\end\{matrix\} \\right\.\\ \\backslash tag1\\\]",
        lambda _: """\\begin{equation}
\\label{eq:eirb}
Y =
\\begin{cases}
F_{in} \\otimes F_{mid} \\otimes F_{out} \\otimes X, & C_{in} \\ne C_{mid}, \\\\
F_{mid} \\otimes F_{out} \\otimes X, & C_{in}=C_{mid},\\ \\mathrm{exp}=\\mathrm{True}, \\\\
F_{mid} \\otimes F_{out} \\otimes X, & C_{in}=C_{mid},\\ \\mathrm{exp}=\\mathrm{False}.
\\end{cases}
\\end{equation}""",
        body,
        flags=re.S,
    )

    formula_replacements = {
        r"\[AttenH\  = \ \sigma(GN(Concat(DWConv1d\_ ki(X\_ Hi))))\]":
            r"\begin{equation}\n\label{eq:smsa-h}\nA_H = \sigma\left(\operatorname{GN}\left(\operatorname{Concat}\left(\operatorname{DWConv1D}_{k_i}(X_{H_i})\right)\right)\right)\n\end{equation}",
        r"\[AttenW\  = \ \sigma(GN(Concat(DWConv1d\_ ki(X\_ Wi))))\ \ \ \ (2)\]":
            r"\begin{equation}\n\label{eq:smsa-w}\nA_W = \sigma\left(\operatorname{GN}\left(\operatorname{Concat}\left(\operatorname{DWConv1D}_{k_i}(X_{W_i})\right)\right)\right)\n\end{equation}",
        r"\[SMSA\  = \ X\  \otimes \ AttenH\  \otimes \ AttenW\]":
            r"\begin{equation}\n\label{eq:smsa}\n\operatorname{SMSA}(X) = X \otimes A_H \otimes A_W\n\end{equation}",
        r"\[X\_ attn\  = \ Attention(Q,K,V)\  = \ Softmax(QK\hat{}T/\sqrt{}d)V\ \ \ \ (3)\]":
            r"\begin{equation}\n\label{eq:attention}\nX_{attn} = \operatorname{Attention}(Q,K,V) = \operatorname{Softmax}\left(\frac{QK^{T}}{\sqrt{d}}\right)V\n\end{equation}",
        r"\[PSCA(S)\  = \ X\_ S\  \otimes \ \sigma(Pool(AvgPool(X\_ attn)))\ \ \ \ (4)\]":
            r"\begin{equation}\n\label{eq:pcsa}\n\operatorname{PCSA}(S) = X_S \otimes \sigma\left(\operatorname{Pool}\left(\operatorname{AvgPool}(X_{attn})\right)\right)\n\end{equation}",
        r"\[SCSA(X)\  = \ PCSA(SMSA(X))\ \ \ \ (5)\]":
            r"\begin{equation}\n\label{eq:scsa}\n\operatorname{SCSA}(X) = \operatorname{PCSA}\left(\operatorname{SMSA}(X)\right)\n\end{equation}",
        r"\[O\  = \ Linear(X)\ \ \ \ (6)\]":
            r"\begin{equation}\n\label{eq:dysample-offset}\nO = \operatorname{Linear}(X)\n\end{equation}",
        r"\[S\  = \ G\  + \ O\ \ \ \ \ \ \ \ (7)\]":
            r"\begin{equation}\n\label{eq:dysample-sampling}\nS = G + O\n\end{equation}",
        r"\[X'\  = \ GridSample(X,S)\ \ \ \ (8)\]":
            r"\begin{equation}\n\label{eq:dysample-output}\nX' = \operatorname{GridSample}(X,S)\n\end{equation}",
        r"\[Precision\  = \ TP/(TP + FP)\  \times \ 100\%\ \ \ \ (9)\]":
            r"\begin{equation}\n\label{eq:precision}\n\operatorname{Precision} = \frac{TP}{TP+FP} \times 100\%\n\end{equation}",
        r"\[Recall\  = \ TP/(TP + FN)\  \times \ 100\%\ \ \ \ \ \ \ (10)\]":
            r"\begin{equation}\n\label{eq:recall}\n\operatorname{Recall} = \frac{TP}{TP+FN} \times 100\%\n\end{equation}",
        r"\[AP\  = \ \int ₀¹\ P(R)dR\  = \ \Sigma ₙ₌₁ᴺ\ P(n)\Delta R(n)\ \ \ \ (11)\]":
            r"\begin{equation}\n\label{eq:ap}\nAP = \int_{0}^{1} P(R)\,dR = \sum_{n=1}^{N} P(n)\Delta R(n)\n\end{equation}",
        r"\[mAP50\  = \ (1/C)\ \Sigma ᶜ₌₁\ AP50,c\ \ \ \ \ \ \ \ \ (12)\]":
            r"\begin{equation}\n\label{eq:map50}\nmAP_{50} = \frac{1}{C}\sum_{c=1}^{C} AP_{50}^{(c)}\n\end{equation}",
        r"\[mAP50 - 95\  = \ (1/C)\ \Sigma ᶜ₌₁\ AP50 - 95,c\ \ \ (13)\]":
            r"\begin{equation}\n\label{eq:map5095}\nmAP_{50:95} = \frac{1}{C}\sum_{c=1}^{C} AP_{50:95}^{(c)}\n\end{equation}",
    }
    for old, new in formula_replacements.items():
        body = body.replace(old, new.replace(r"\n", "\n"))

    body = body.replace(r"\(Cin\  = = \ Cout\)", r"\(C_{in}=C_{out}\)")
    body = body.replace(r"\(Cin(P4)\  + \ Cin(P3)\  = = \ Cmid(P3)\)", r"\(C_{in}(P4)+C_{in}(P3)=C_{mid}(P3)\)")
    body = body.replace(r"\(Fin\  \in \ R\hat{}(1,1,Cin,Cmid)、Fout\  \in \ R\hat{}(1,1,Cmid,Cout)、Fmid\  \in \ R\hat{}(k,k,1,Cmid)\)", r"\(F_{in}\in R^{1\times1\times C_{in}\times C_{mid}}\)、\(F_{out}\in R^{1\times1\times C_{mid}\times C_{out}}\)、\(F_{mid}\in R^{k\times k\times1\times C_{mid}}\)")
    body = body.replace(r"输入通道数为\(Cin,Cmid\)是倒瓶颈中的扩展通道数,\(\text{Cout}\)是输出通道数。卷积过程如公式(1)所示:", r"其中，\(C_{in}\) 为输入通道数，\(C_{mid}\) 为倒瓶颈中的扩展通道数，\(C_{out}\) 为输出通道数。卷积过程如公式\eqref{eq:eirb}所示:")
    body = body.replace("其中Xi和Xw是沿高度和宽度分解的特征,ki表示不同的核大小,σ是Sigmoid函数,GN是组归一化。", r"其中，\(X_{H_i}\) 和 \(X_{W_i}\) 分别表示沿高度和宽度方向分解的特征，\(k_i\) 表示不同卷积核大小，\(\sigma\) 为 Sigmoid 函数，\(\operatorname{GN}\) 为组归一化。")
    body = body.replace("其中Xs是来自SMSA的输入,Q、K、V是池化特征的投影。", r"其中，\(X_S\) 是来自 SMSA 的输入，\(Q\)、\(K\)、\(V\) 是池化特征的投影。")
    body = re.sub(r"NeuroLite[\s\-\u001e\u2010-\u2015\u2212]+YOLO", "NeuroLite-YOLO", body)

    research_status = r"""\subsection{国内外研究现状}

医学影像智能分析是深度学习在临床辅助诊断中的重要应用方向，其中脑肿瘤 MRI 图像检测因其病灶形态复杂、边界模糊和类别差异明显等特点，长期受到国内外研究者关注。早期研究主要围绕分类和分割任务展开，利用卷积神经网络从 MRI 图像中自动提取纹理、形态和语义特征。例如，Badža 和 Barjaktarović 使用卷积神经网络完成脑肿瘤 MRI 图像分类，验证了深度特征在脑肿瘤识别任务中的有效性\textsuperscript{[3]}；Ranjbarzadeh 等则将深度学习与注意力机制应用于多模态 MRI 脑肿瘤分割，说明注意力机制有助于突出病灶相关区域并提升医学图像分析性能\textsuperscript{[4]}。这些研究为脑肿瘤智能诊断提供了重要基础，但分类任务通常只能判断图像是否存在病灶，分割任务又往往需要更精细的像素级标注，实际部署成本较高。因此，能够同时给出病灶类别和位置的目标检测方法逐渐成为脑肿瘤辅助诊断研究中的重要方向。

在目标检测领域，YOLO 系列模型因端到端、推理速度快和部署友好等特点，被广泛应用于实时检测任务。随着 YOLO 框架不断演进，研究者开始将其引入医学影像检测场景，并围绕模型精度、轻量化和泛化能力进行改进。国外研究中，RCS-YOLO 针对脑肿瘤检测任务引入重参数化卷积和通道 shuffle 等结构，在提高检测速度的同时保持较高精度\textsuperscript{[10]}；PK-YOLO 将预训练知识引入 YOLO 检测框架，用于多平面 MRI 切片中的脑肿瘤检测，体现了知识迁移在医学小样本和复杂场景中的应用潜力\textsuperscript{[7]}。这些方法说明，面向脑肿瘤检测任务，仅依赖通用目标检测框架往往难以充分适配医学图像特征，需要结合病灶区域小、边界不清晰和类别间差异细微等特点进行结构优化。

国内相关研究也在快速推进，尤其关注 YOLO 模型在 MRI 脑肿瘤检测中的轻量化改进与临床可部署性。Chen 等基于改进 YOLO11n 开展 MRI 脑肿瘤检测研究，在公开数据集上报告了 97.2\% 的 mAP@50 和 93.8\% 的召回率，并将计算量从 6.4 GFLOPs 降至 4.8 GFLOPs，表明轻量化结构设计能够在保持较高检测精度的同时降低推理成本\textsuperscript{[23]}。与此同时，MobileNetV2 提出的倒残差结构和线性瓶颈为轻量化网络设计提供了重要思路\textsuperscript{[8]}；SE-Net、CBAM 以及 SCSA 等注意力机制则从通道、空间及二者协同关系角度提升特征表达能力\textsuperscript{[11,12,13]}；CARAFE、DySample 等上采样方法进一步从特征重建角度改善密集预测任务中的空间细节保留\textsuperscript{[14,15]}。这些工作为构建高效、轻量且具有较好定位能力的医学目标检测模型提供了技术支撑。

总体来看，国内外关于脑肿瘤智能检测的研究已经从早期分类、分割逐步扩展到实时目标检测和轻量化部署，并在 YOLO 改进、注意力增强和高效特征融合等方面取得了一定进展。但现有方法仍存在一些不足：一方面，高精度模型通常伴随较大的参数量和计算量，在基层医院、移动端或边缘设备上的部署难度较高；另一方面，过度轻量化又可能削弱模型对小病灶、模糊边界和复杂背景的表达能力，导致漏检或定位不准。如何在模型轻量化、检测精度和部署效率之间取得平衡，仍是脑肿瘤检测模型走向实际应用需要解决的关键问题。基于此，本文围绕轻量化主干、协同注意力和动态上采样三个方面展开改进，提出 NeuroLite-YOLO，以提升脑肿瘤检测模型在资源受限场景下的实用性。"""

    body = body.replace(r"\subsection{研究内容与贡献}", research_status + "\n\n" + r"\subsection{研究内容与贡献}", 1)

    body = body.replace(
        """为进一步验证所提算法的优势,将NeuroLite-YOLO与其他主流检测算法进行了比较。比较包括通用轻量级模型(YOLOv11n、YOLOv11s、YOLOv12n、YOLOv12s)和专门为脑肿瘤检测设计的先进开源算法,即PK-YOLO和RCS-YOLO。如表1所示,在轻量级设计方面,NeuroLite-YOLO在所有列出的模型中拥有最低的参数量(1.896M)和计算复杂度(4.393
GFLOPs)。具体而言,其参数量仅为YOLOv11n的73.2\%和YOLOv12n的75.2\%,突显了其卓越的效率。

在精度方面,与类似规模的模型(如YOLOv12n)相比,NeuroLite-YOLO以更低的参数量展现出更高的检测精度,实现了0.908的mAP50。虽然YOLOv11s模型实现了略高的检测精度(0.910),但其参数量和计算复杂度分别是NeuroLite-YOLO的4.97倍和4.90倍。此外,本研究还将NeuroLite-YOLO与其他先进算法(如PK-YOLO)进行了比较。

PK-YOLO算法具有高精度(mAP50为0.947),但计算复杂度为337.6
GFLOPs,参数量为109.43M,显著高于本文提出的改进模型。""",
        """为进一步评估所提算法的精度与效率权衡，本文将 NeuroLite-YOLO 与 YOLOv11n、YOLOv11s、YOLOv12n、YOLOv12s 等通用检测模型，以及 PK-YOLO、RCS-YOLO 等脑肿瘤检测相关方法进行比较。为保证参数量和计算量统计口径一致，所有模型的参数量和 GFLOPs 均按 \(640\times640\) 输入尺寸统计。表1中的检测指标用于反映各模型在同一脑肿瘤检测任务上的相对表现；若部分对比模型来自复现实验或公开实现，其训练配置、数据划分和代码实现差异可能对结果产生影响，因此本文更侧重比较其精度-效率趋势，而非将单个数值视为绝对优劣。

从轻量化角度看，NeuroLite-YOLO 的参数量为 1.896M，GFLOPs 为 4.393，均为表中最低。与 YOLOv11n 和 YOLOv12n 相比，NeuroLite-YOLO 在参数量和计算量上进一步降低，同时保持了较高的检测精度。其 mAP50 为 0.908，高于 YOLOv11n 和 YOLOv12n，接近参数量更大的 YOLOv11s 与 YOLOv12s；其 mAP50-95 为 0.670，也与 YOLOv11s、YOLOv12s 的结果较为接近。

需要注意的是，PK-YOLO 在 mAP50、mAP50-95 和 Recall 上取得了更高结果，说明大型或专门设计的脑肿瘤检测模型仍具有精度优势；但其参数量和计算量分别达到 109.433M 和 337.6 GFLOPs，远高于本文模型。RCS-YOLO 的 Precision 和 Recall 也较高，但计算成本同样明显更大。因此，NeuroLite-YOLO 的主要优势并非单项精度指标绝对最优，而是在较低计算成本下取得接近较大模型的检测性能，更适合资源受限场景下的部署。"""
    )

    body = body.replace(
        """实验结果表明,NeuroLite-YOLO成功实现了检测性能和计算效率之间的最优平衡。它不仅优于其他轻量级对手,还为资源密集型大型模型提供了实用而强大的替代方案,使其非常适合实际临床部署。""",
        """实验结果表明，NeuroLite-YOLO 在参数量和计算量方面具有明显优势，并在 mAP50、mAP50-95 等指标上保持了与更大规模模型接近的检测性能。与追求最高检测精度的模型相比，本文方法更突出的是轻量化和部署友好性，因此可作为资源受限临床或边缘设备场景中的一种折中方案。"""
    )

    body = body.replace(
        """本次实验核心旨在解答两项关键问题：各项改进模块单独作用时，能否对脑肿瘤检测的核心指标（如准确率、召回率、Dice系数等）产生显著提升，以验证各模块设计的合理性与有效性；三项改进模块联合应用时，模块间是否存在协同互补效应及性能叠加增益，同时排查模块间冗余或性能权衡问题，确保联合模型整体性能达到最优。""",
        """本次实验核心旨在解答两项关键问题：各项改进模块单独作用时，能否对脑肿瘤检测的核心指标（如 Precision、Recall、mAP50 和 mAP50-95）产生有效改善，以验证各模块设计的合理性；三项改进模块联合应用时，模块间是否存在协同互补效应或性能权衡，从而为最终模型在精度优先或召回优先场景中的选择提供依据。"""
    )

    body = body.replace(
        """所有指标均以训练至 100
轮（epoch=100）时的最终模型性能结果为准，通过各组别间的横向对比，明确各项改进模块的有效性及多模块联合的叠加增益效果。其中，Precision""",
        """所有指标均以训练至 100
轮（epoch=100）时的最终模型性能结果为准，通过各组别间的横向对比，分析各项改进模块对精度、召回率和综合检测性能的影响。需要说明的是，消融实验结果主要用于观察模块增减带来的相对变化；由于深度学习训练存在随机初始化、数据增强和优化过程波动，单次实验结果不能完全等同于统计显著性结论。其中，Precision"""
    )

    body = body.replace(
        """在 Exp2 基础上加入 DySample 上采样模块得到 Exp3
后，模型召回率（Recall）提升至本组最高水平，证明 DySample
能够增强模型对小目标及模糊病灶的感知能力，显著降低漏检率；但 mAP
指标略低于
Exp2，体现出检测任务中召回率提升与检测精度之间存在一定权衡关系。

综上所述，轻量化主干、SCSA 注意力机制与 DySample
上采样模块三项改进均对模型性能提升具有正向作用，且各模块在特征提取、注意力聚焦与目标召回层面形成互补，充分验证了本文所提改进方案在医学影像目标检测任务中的有效性与合理性。""",
        """在 Exp2 基础上加入 DySample 上采样模块得到 Exp3 后，模型 Recall 提升至 0.87342，为本组最高，说明 DySample 有助于提高病灶检出能力，尤其可能减少小目标或边界模糊病灶的漏检。然而，Exp3 的 Precision、mAP50 和 mAP50-95 均低于 Exp2，表明该模块在提高召回率的同时也可能引入更多误检或定位误差。因此，DySample 并非带来全面指标提升，而是在召回率和精度之间形成了较明显的权衡。

综上所述，轻量化主干和 SCSA 注意力机制对 mAP 指标提升较为稳定，其中 Exp2 在 mAP50 和 mAP50-95 上取得最优结果，更适合精度优先的检测场景；加入 DySample 后的 Exp3 召回率最高，更适合漏检代价较高、强调筛查敏感性的应用场景。本文最终模型的选择应结合具体临床需求：若强调综合定位精度，可优先采用 Exp2 配置；若强调尽可能检出病灶，可采用 Exp3 配置。"""
    )

    body = body.replace(
        """在公开脑肿瘤 MRI 数据集上的对比实验结果表明，NeuroLite-YOLO 参数量仅
1.896 M，计算量为 4.393 GFLOPs，显著低于 YOLOv11n、YOLOv12n
等轻量级基线模型；在 mAP50、mAP50‑95
等关键指标上取得具有竞争力的结果，且在病灶聚焦能力、假阳性抑制与边界框回归精度上具有明显优势。本文同步完成基于
Gradio
的可视化检测系统，实现模型推理、参数调节、结果可视化与批量处理，验证了所提方法的工程实用性与部署可行性。

本文所提 NeuroLite-YOLO
在轻量化、实时性与检测精度之间取得良好平衡，能够满足临床边缘设备与资源受限场景的自动化脑肿瘤检测需求，为医学影像实时辅助诊断提供有效技术方案。未来工作将围绕多中心、多模态临床数据开展模型验证与泛化能力提升，进一步优化网络结构与推理效率，并探索其在术中导航、急诊筛查等临床场景中的落地应用。""",
        """在公开脑肿瘤 MRI 数据集上的对比实验结果表明，NeuroLite-YOLO 参数量为
1.896 M，计算量为 4.393 GFLOPs，低于表中 YOLOv11n、YOLOv12n 等轻量级基线模型；在 mAP50、mAP50-95
等指标上保持了与部分更大模型接近的检测性能。消融实验进一步表明，轻量化主干和 SCSA 注意力机制对综合检测精度提升较为稳定，而 DySample 上采样模块主要提升召回率，但也会带来一定精度权衡。本文同步完成基于
Gradio
的可视化检测系统，实现模型推理、参数调节、结果可视化与批量处理，验证了所提方法的工程实用性与部署可行性。

本文所提 NeuroLite-YOLO
在轻量化和检测精度之间取得了较好的折中，适用于对计算资源较敏感的自动化脑肿瘤检测场景。未来工作将围绕多中心、多模态临床数据开展模型验证与泛化能力提升，并通过多随机种子实验、类别级误差分析和真实临床数据测试进一步评估模型的稳定性与临床适用性。"""
    )

    organization = r"""\subsection{论文组织结构}

本文共分为六章，各章节内容安排如下：

第一章为绪论，介绍脑肿瘤检测的研究背景与意义，梳理国内外研究现状，并概括本文的主要研究内容、贡献和论文组织结构。

第二章为相关工作，围绕轻量级检测架构、注意力机制和高保真上采样方法进行综述，为本文模型设计提供理论和技术基础。

第三章为方法论，详细介绍 NeuroLite-YOLO 的总体架构，以及高效倒残差瓶颈、堆叠倒瓶颈模块、条件融合颈部、空间与通道协同注意力和动态上采样模块的设计思路。

第四章为实验与结果分析，说明实验环境、数据集、评价指标和训练配置，并通过对比实验、消融实验和可视化分析验证所提方法的有效性。

第五章为系统设计与实现，介绍基于 Gradio 的脑肿瘤检测可视化系统，包括图像输入、参数调节、检测结果展示、文本报告生成和批量推理等功能。

第六章为结论，总结全文工作，分析方法的优势与局限，并展望未来在多中心数据验证、模型泛化能力提升和临床部署方面的研究方向。"""

    body = body.replace(r"\end{quote}" + "\n" + r"\section{相关工作}", r"\end{quote}" + "\n" + organization + "\n" + r"\section{相关工作}", 1)

    body = body.replace(
        """这类方法核心逻辑是把检测任务分成两个独立步骤，先是经由区域提议网络生成可能有病灶的候选区域，接着对这些候选区域做精细化分类与边界框回归，以此来达成病灶的精准定位与识别。两阶段方法虽能借由分步优化达成较高检测精度，在复杂医学影像的多病灶检测方面有一定优势，然而其内在缺陷却对其在临床场景中的广泛应用造成了限制。分步计算致使算法推理速度偏慢，就拿Faster
R-CNN来说，其单帧影像推理时间大约是0.1秒，很难满足急诊、术中导航等对时间要求较高的临床任务需求。并且复杂的网络结构需要大量计算资源、显存的支持，这对基层医院的硬件条件提出了较高标准。同时模型参数量较多（约140M），不利于进行轻量化部署。YOLO框架的出现完全打破了两阶段检测的局限，其核心创新之处在于把病灶检测和分类任务统一整合到单次快速前向传播过程中，达成了端到端的检测与识别，从根本上提高算法的推理效率、部署灵活性。从技术原理方面来讲，YOLO框架会把输入的医学影像，MRI、CT图像等，划分成S×S的网格。每个网格担负着预测多个边界框的任务。每个边界框当中，不但有病灶的位置信息，包括中心坐标、宽高，而且还有置信度、类别概率。最终经过非极大值抑制，也就是NMS，挑选出最优的检测结果。输出张量能够表示成(S,S,B×(5+C))，这里面B是边界框数量，C是类别数，5表示位置信息与置信度。损失函数是由边界框回归损失，也就是CIOU损失，分类损失，也就是交叉熵、置信度损失，也就是二值交叉熵所构成，以此来确保。

确保检测精度与速度的平衡。这种一体化的设计使得YOLO框架具备极强的实时性，以最新的YOLOv8、YOLOv11系列为例，其单帧影像推理时间可低至0.02秒，较Faster
R-CNN提速5倍以上，同时模型参数量大幅降低（YOLOv8n仅为3.7M），具备良好的轻量化特性，可适配边缘设备与基层医院的硬件条件，成为时间敏感型临床任务的理想选择。""",
        """这类方法核心逻辑是把检测任务分成两个独立步骤，先经由区域提议网络生成可能存在病灶的候选区域，再对候选区域进行分类与边界框回归，以完成病灶定位与识别。两阶段方法通常具有较强的检测精度，但其候选区域生成、特征提取和分类回归流程相对复杂，对计算资源和显存提出了更高要求。以 Faster R-CNN 为代表的两阶段检测框架通过区域提议网络显著提升了检测效率，原论文在 VGG-16 骨干网络上报告了约 5 fps 的整体检测速度\textsuperscript{[16]}，但与面向实时部署的单阶段检测器相比，其推理流程仍更复杂，不利于在基层医院或边缘设备上进行轻量化部署。

YOLO框架的出现推动了单阶段目标检测方法的发展。该类方法将目标定位与类别预测统一到一次前向传播过程中，省去了独立候选区域生成步骤，从而提升了推理效率和部署灵活性。从技术原理方面来讲，YOLO框架会把输入的医学影像，MRI、CT图像等，划分成\(S\times S\)的网格。每个网格负责预测多个边界框，每个边界框包含中心坐标、宽高、置信度和类别概率。最终经过非极大值抑制，即 NMS，筛选出最优检测结果。输出张量通常可表示为\(S\times S\times B(5+C)\)，其中 \(B\) 是边界框数量，\(C\) 是类别数，5 表示位置信息与置信度。损失函数一般由边界框回归损失、分类损失和置信度损失共同构成，以兼顾定位精度、分类准确性和检测效率。YOLOv11、YOLOv12 等后续模型进一步引入 C3k2、C2PSA、注意力机制和高效聚合结构，在通用目标检测任务中持续优化精度与速度的平衡\textsuperscript{[6,9]}。"""
    )

    body = body.replace(
        """在MRI脑肿瘤检测这一典型临床场景中，YOLO框架的有效性已得到众多研究的充分验证。脑肿瘤作为中枢神经系统的高危疾病，具有形态不规则、异质性强、亚型多样如胶质瘤、脑膜瘤、垂体瘤等的特点，早期精准检测与亚型识别对治疗方案制定和患者预后至关重要，而MRI凭借其多序列成像能力，成为脑肿瘤诊断的核心影像手段，但人工阅片不仅耗时费力，还易因病灶微小、边界模糊等问题出现漏诊、误诊。现有研究表明，经优化的YOLO模型在MRI脑肿瘤检测中表现优异：基于Kaggle公开脑肿瘤数据集训练的改进型YOLOv11n模型，其平均精度（mAP@50）可达97.2\%，召回率达93.8\%，不仅能精准定位脑肿瘤区域，还能有效区分不同肿瘤亚型，较基线模型精度提升的同时，计算量降低25\%，具备良好的临床适配性；另有研究通过在YOLO模型中集成注意力机制，进一步提升了微小肿瘤的检测能力，在脑胶质瘤等恶性肿瘤的早期筛查中展现出显著优势\textsuperscript{{[}7{]}}，为临床医生提供了高效、精准的辅助诊断工具，有效减少了阅片时间，提升了诊断准确率，尤其适用于基层医院和急诊场景的脑肿瘤快速筛查。""",
        """在MRI脑肿瘤检测这一典型临床场景中，YOLO框架的有效性已得到多项研究验证。脑肿瘤具有形态不规则、异质性强、亚型多样等特点，早期精准检测与亚型识别对治疗方案制定和患者预后至关重要。MRI凭借多序列成像能力，已成为脑肿瘤诊断的重要影像手段，但人工阅片不仅耗时费力，还可能因病灶微小、边界模糊等问题出现漏诊或误诊。现有研究表明，经优化的YOLO模型在MRI脑肿瘤检测中表现出较好潜力：例如，一项基于公开脑肿瘤MRI数据集的改进 YOLO11n 研究报告了 97.2\% 的 mAP@50 和 93.8\% 的召回率，同时将 GFLOPs 从 6.4 降至 4.8\textsuperscript{[23]}；PK-YOLO 则将预训练知识引入 YOLO 检测框架，用于多平面 MRI 切片中的脑肿瘤检测\textsuperscript{[7]}；RCS-YOLO 通过重参数化卷积和通道 shuffle 结构提升脑肿瘤检测的速度与精度\textsuperscript{[10]}。这些研究说明，围绕 YOLO 框架开展轻量化结构设计、预训练知识迁移和注意力增强，是推动脑肿瘤检测模型临床部署的重要方向。"""
    )
    body = re.sub(
        r"在MRI脑肿瘤检测这一典型临床场景中，YOLO框架的有效性已得到众多研究的充分验证。.*?尤其适用于基层医院和急诊场景的脑肿瘤快速筛查。",
        r"在MRI脑肿瘤检测这一典型临床场景中，YOLO框架的有效性已得到多项研究验证。脑肿瘤具有形态不规则、异质性强、亚型多样等特点，早期精准检测与亚型识别对治疗方案制定和患者预后至关重要。MRI凭借多序列成像能力，已成为脑肿瘤诊断的重要影像手段，但人工阅片不仅耗时费力，还可能因病灶微小、边界模糊等问题出现漏诊或误诊。现有研究表明，经优化的YOLO模型在MRI脑肿瘤检测中表现出较好潜力：例如，一项基于公开脑肿瘤MRI数据集的改进 YOLO11n 研究报告了 97.2\% 的 mAP@50 和 93.8\% 的召回率，同时将 GFLOPs 从 6.4 降至 4.8\textsuperscript{[23]}；PK-YOLO 则将预训练知识引入 YOLO 检测框架，用于多平面 MRI 切片中的脑肿瘤检测\textsuperscript{[7]}；RCS-YOLO 通过重参数化卷积和通道 shuffle 结构提升脑肿瘤检测的速度与精度\textsuperscript{[10]}。这些研究说明，围绕 YOLO 框架开展轻量化结构设计、预训练知识迁移和注意力增强，是推动脑肿瘤检测模型临床部署的重要方向。",
        body,
        flags=re.S,
    )
    body = body.replace("\textsuperscript", r"\textsuperscript")
    body = body.replace("\times", r"\times")

    body = body.replace("\\begin{longtable}[]{@{}lllllll@{}}", "\\begin{longtable}{@{}lllllll@{}}")
    body = body.replace("\\begin{longtable}[]{@{}llllllll@{}}", "\\begin{longtable}{@{}llllllll@{}}")

    old_comparison_table = r"""\begin{longtable}{@{}lllllll@{}}
\toprule
\endhead
\textbf{模型} & \textbf{参数量(M)} & \textbf{GFLOPs(G)} &
\textbf{精确率} & \textbf{召回率} & \textbf{mAP50} &
\textbf{mAP50-95}\tabularnewline
YOLOv11n & 2.590 & 6.443 & 0.885 & 0.841 & 0.900 & 0.660\tabularnewline
YOLOv11s & 9.428 & 21.553 & 0.879 & 0.848 & 0.910 & 0.671\tabularnewline
YOLOv12n & 2.520 & 5.891 & 0.855 & 0.803 & 0.873 & 0.636\tabularnewline
YOLOv12s & 9.098 & 19.580 & 0.879 & 0.848 & 0.911 & 0.672\tabularnewline
PK-YOLO & 109.433 & 337.6 & 0.918 & \textbf{0.873} & \textbf{0.947} &
\textbf{0.679}\tabularnewline
RCS-YOLO & 50.598 & 105.2 & 0.922 & 0.870 & 0.872 & 0.615\tabularnewline
Ours & \textbf{1.896} & \textbf{4.393} & \textbf{0.896} & 0.850 & 0.908
& 0.670\tabularnewline
\bottomrule
\end{longtable}

\captionof{table}{模型对比实验}"""
    new_comparison_table = r"""\begin{table}[htbp]
\centering
\caption{不同模型在脑肿瘤检测任务上的性能对比。参数量和 GFLOPs 越低表示模型越轻量，Precision、Recall、mAP50 和 mAP50-95 越高表示检测性能越好。加粗表示每一列的最优结果。}
\label{tab:model_comparison}
\setlength{\tabcolsep}{7pt}
\renewcommand{\arraystretch}{1.18}
\resizebox{\textwidth}{!}{%
\begin{tabular}{lcccccc}
\toprule
\multirow{2}{*}{\textbf{模型}} & \multicolumn{2}{c}{\textbf{模型复杂度}} & \multicolumn{4}{c}{\textbf{检测性能}} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-7}
 & \textbf{参数量(M)} & \textbf{GFLOPs(G)} & \textbf{Precision} & \textbf{Recall} & \textbf{mAP50} & \textbf{mAP50-95} \\
\midrule
YOLOv11n & 2.590 & 6.443 & 0.885 & 0.841 & 0.900 & 0.660 \\
YOLOv11s & 9.428 & 21.553 & 0.879 & 0.848 & 0.910 & 0.671 \\
YOLOv12n & 2.520 & 5.891 & 0.855 & 0.803 & 0.873 & 0.636 \\
YOLOv12s & 9.098 & 19.580 & 0.879 & 0.848 & 0.911 & 0.672 \\
PK-YOLO & 109.433 & 337.600 & 0.918 & \textbf{0.873} & \textbf{0.947} & \textbf{0.679} \\
RCS-YOLO & 50.598 & 105.200 & \textbf{0.922} & 0.870 & 0.872 & 0.615 \\
\textbf{Ours} & \textbf{1.896} & \textbf{4.393} & 0.896 & 0.850 & 0.908 & 0.670 \\
\bottomrule
\end{tabular}
}
\end{table}"""
    body = body.replace(old_comparison_table, new_comparison_table)

    chapter_summaries = [
        (
            r"\section{相关工作}",
            r"""\subsection{本章小结}

本章首先阐述了脑肿瘤 MRI 图像检测的研究背景与实际意义，指出轻量化、精确定位和临床部署效率是当前智能辅助诊断模型需要重点解决的问题。随后，围绕国内外研究现状梳理了脑肿瘤检测、YOLO 系列目标检测模型、轻量化网络结构、注意力机制和高质量上采样方法等相关工作，并在此基础上明确了本文的研究内容、主要贡献和章节安排。通过本章分析可以看出，现有方法在检测精度和模型效率之间仍存在权衡空间，这也为后续提出 NeuroLite-YOLO 提供了研究依据。""",
        ),
        (
            r"\section{方法论}",
            r"""\subsection{本章小结}

本章围绕脑肿瘤检测任务所涉及的关键技术进行了梳理，重点介绍了目标检测方法、YOLO 系列模型、轻量化网络设计、注意力机制以及上采样方法等内容。通过对相关技术路线的分析可以看出，YOLO 框架具备较好的实时检测能力，轻量化结构有助于降低部署成本，注意力机制和高质量上采样方法则能够增强模型对病灶区域和空间细节的表达能力。这些技术基础共同支撑了本文后续网络结构的设计与改进。""",
        ),
        (
            r"\section{实验与结果分析}",
            r"""\subsection{本章小结}

本章详细介绍了 NeuroLite-YOLO 的整体结构和核心模块设计。针对轻量化检测网络中特征提取能力不足、特征融合冗余以及空间细节易丢失等问题，本文分别引入高效倒残差瓶颈、堆叠倒瓶颈模块、条件融合颈部、空间与通道协同注意力机制以及动态上采样模块。各模块在降低参数量和计算复杂度的同时，尽可能保持模型对脑肿瘤病灶区域的表达与定位能力，为后续实验验证提供了完整的方法基础。""",
        ),
        (
            r"\section{系统设计与实现}",
            r"""\subsection{本章小结}

本章从实验环境、数据集、评价指标、对比实验、消融实验和可视化分析等方面对本文方法进行了系统验证。实验结果表明，NeuroLite-YOLO 在显著降低参数量和计算量的同时，能够保持具有竞争力的检测性能，体现出较好的精度与效率平衡。消融实验进一步说明，轻量化主干、协同注意力机制和动态上采样模块对模型性能具有不同程度的贡献；可视化结果也表明，改进模型能够较好地关注脑肿瘤病灶区域。""",
        ),
        (
            r"\section{结论}",
            r"""\subsection{本章小结}

本章完成了脑肿瘤检测可视化系统的设计与实现，围绕模型加载、图像上传、检测推理、结果展示和交互界面等功能进行了说明。系统基于训练得到的 NeuroLite-YOLO 模型构建，能够以直观方式展示脑肿瘤检测结果，验证了本文方法在工程应用层面的可用性。该系统为后续模型部署、临床辅助演示和进一步功能扩展提供了基础。""",
        ),
    ]
    for anchor, summary in chapter_summaries:
        if summary not in body:
            body = body.replace(anchor, summary + "\n\n" + anchor, 1)

    ref_items = []
    chunks = re.split(r"\n\s*\n(?=\{\[\}\d+\{\]\})", references)
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        m = re.match(r"\{\[\}(\d+)\{\]\}\s*(.*)", chunk, re.S)
        if m:
            num, item = m.groups()
            item = re.sub(r"\s+", " ", item.strip())
            ref_items.append(rf"\bibitem{{ref{num}}} {item}")

    ref_items.append(r"\bibitem{ref23} Chen J, Yang T, Xie L, Yang L, Zhao H. Application of algorithms based on improved YOLO in MRI image detection of brain tumors. Frontiers in Neurology, 2025, 16: 1646476.")
    refs_tex = "\\begin{thebibliography}{99}\n" + "\n\n".join(ref_items) + "\n\\end{thebibliography}"
    return body + "\n\n\\newpage\n\\addcontentsline{toc}{section}{参考文献}\n" + refs_tex + "\n"


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "images").mkdir(parents=True)

    shutil.copytree(WORK / "images" / "media", OUT / "images" / "media")
    for name in ["gbt7714.sty", "gbt7714-numerical.bst", "ref.bib"]:
        shutil.copy2(TEMPLATE_DIR / name, OUT / name)

    body = clean_body(BODY.read_text(encoding="utf-8"))

    cn_abstract = (
        "在医学影像辅助诊断场景中，基于深度学习的脑肿瘤检测是提升影像筛查效率和辅助医生制定诊疗方案的重要手段。"
        "然而，脑肿瘤在形态、大小、位置和边界清晰度等方面存在显著差异，MRI 图像中还常伴随复杂背景与病灶边界模糊等问题，"
        "给模型的特征提取和目标定位带来了较大挑战。现有目标检测方法，尤其是 YOLO 系列模型，虽然在实时检测任务中表现出较强潜力，"
        "但部分高精度模型仍存在参数量大、计算复杂度高和推理成本较高等问题，限制了其在基层医院、边缘设备和资源受限临床环境中的实际部署。"
        "同时，轻量化网络在压缩模型规模的过程中容易造成特征表达能力下降，进而影响小目标病灶和边界模糊病灶的检出效果。"
        "针对上述问题，本文提出了一种面向脑肿瘤检测的轻量级目标检测网络 NeuroLite-YOLO。首先，基于 YOLOv8n 架构构建整体检测框架，"
        "并引入高效倒残差瓶颈（EIRB）以降低主干网络计算开销，增强轻量化特征提取能力。其次，设计由堆叠倒瓶颈模块（SIBM）和条件融合颈部"
        "（CF-Neck）组成的轻量化特征融合结构，在减少冗余卷积计算的同时提升多尺度特征传递效率。进一步地，本文引入空间与通道协同注意力"
        "（SCSA）机制以增强模型对关键病灶区域的关注能力，并结合动态上采样模块改善特征重建过程中的空间细节保留，从而提升目标定位和召回能力。"
        "最后，本文在公开 Medical Image Dataset-Brain Tumor Detection 数据集上进行了实验验证，并从检测精度、模型复杂度、消融分析和可视化效果"
        "等方面对所提方法进行了系统评估。实验结果表明，NeuroLite-YOLO 在显著降低参数量和计算量的同时保持了具有竞争力的检测性能，体现出较好的"
        "精度与效率权衡；消融实验进一步表明，轻量化主干和 SCSA 注意力机制能够稳定提升综合检测精度，动态上采样模块则有助于提高模型召回率。"
        "此外，本文实现了基于 Gradio 的脑肿瘤检测可视化系统，验证了所提方法的工程可用性和部署潜力。"
    )
    en_abstract = (
        "In medical image-assisted diagnosis, deep learning-based brain tumor detection is an important approach for improving screening "
        "efficiency and supporting clinical decision-making. However, brain tumors vary significantly in shape, size, location, and boundary "
        "clarity, and MRI images often contain complex backgrounds and blurred lesion boundaries, which bring substantial challenges to feature "
        "extraction and target localization. Existing object detection methods, especially YOLO-based models, have shown strong potential in "
        "real-time detection tasks. Nevertheless, some high-accuracy models still suffer from large parameter sizes, high computational complexity, "
        "and considerable inference cost, limiting their deployment in primary hospitals, edge devices, and resource-constrained clinical environments. "
        "Meanwhile, lightweight networks may weaken feature representation during model compression, thereby affecting the detection of small or "
        "ambiguous lesions. "
        "To address these problems, this paper proposes NeuroLite-YOLO, a lightweight object detection network for brain tumor detection. First, "
        "the overall detection framework is built upon YOLOv8n, and an Efficient Inverted Residual Bottleneck (EIRB) is introduced to reduce backbone "
        "computational cost while enhancing lightweight feature extraction. Second, a lightweight feature fusion structure composed of a Stacked "
        "Inverted Bottleneck Module (SIBM) and a Conditional Fusion Neck (CF-Neck) is designed to reduce redundant convolutional computation and "
        "improve multi-scale feature propagation. Furthermore, a Spatial and Channel Synergistic Attention (SCSA) mechanism is incorporated to enhance "
        "the model's focus on salient lesion regions, and a dynamic upsampling module is adopted to preserve spatial details during feature reconstruction, "
        "thereby improving localization and recall. "
        "Finally, experiments are conducted on the public Medical Image Dataset-Brain Tumor Detection dataset, and the proposed method is systematically "
        "evaluated in terms of detection accuracy, model complexity, ablation analysis, and visualization results. Experimental results show that "
        "NeuroLite-YOLO maintains competitive detection performance while substantially reducing parameters and computational cost, demonstrating a "
        "favorable trade-off between accuracy and efficiency. Ablation results further indicate that the lightweight backbone and SCSA attention mechanism "
        "stably improve overall detection accuracy, while the dynamic upsampling module helps increase recall. In addition, a Gradio-based brain tumor "
        "detection visualization system is implemented, verifying the engineering usability and deployment potential of the proposed method."
    )

    main_tex = rf"""% !TeX program = xelatex
% !TeX encoding = UTF-8
\documentclass[a4paper,12pt,fontset=fandol]{{ctexart}}
\usepackage[a4paper, left = 2.5cm, right = 2.0cm, top = 2.5cm, bottom = 2.0cm]{{geometry}}
\usepackage{{graphicx,amsmath,amssymb,tabularx}}
\usepackage{{cite}}
\usepackage[square,numbers,sort&compress]{{natbib}}
\usepackage[mathscr]{{eucal}}
\usepackage[linesnumbered,ruled,vlined]{{algorithm2e}}
\usepackage[hidelinks]{{hyperref}}
\usepackage{{setspace}}
\usepackage{{booktabs}}
\usepackage{{multirow}}
\usepackage{{makecell}}
\usepackage{{caption}}
\usepackage{{fancyhdr}}
\usepackage{{longtable}}
\usepackage{{array}}
\usepackage{{float}}
\usepackage[sort&compress]{{gbt7714}}
\setcounter{{secnumdepth}}{{4}}
\setcounter{{tocdepth}}{{3}}
\IfFontExistsTF{{Times New Roman}}{{\setmainfont{{Times New Roman}}}}{{\setmainfont{{TeX Gyre Termes}}}}
\graphicspath{{{{images/}}}}
\captionsetup{{font={{footnotesize}}}}
\DeclareCaptionLabelFormat{{nospace}}{{#1#2}}
\DeclareCaptionLabelSeparator{{cnperiod}}{{.}}
\captionsetup{{labelformat=nospace,labelsep=cnperiod}}
\pagestyle{{plain}}
\renewcommand{{\headrulewidth}}{{0pt}}
\renewcommand{{\baselinestretch}}{{1.25}}
\renewcommand{{\algorithmcfname}}{{算法}}
\renewcommand\refname{{\leftline{{\normalsize 参考文献：}}}}
\CTEXsetup[name={{,.}}]{{section}}
\newcommand{{\upcite}}[1]{{\textsuperscript{{\textsuperscript{{\cite{{#1}}}}}}}}
\numberwithin{{equation}}{{section}}
\renewcommand\theequation{{\arabic{{section}}-\arabic{{equation}}}}
\renewcommand\thetable{{\arabic{{table}}}}
\renewcommand\thefigure{{\arabic{{figure}}}}
\setlength{{\parindent}}{{2em}}
\renewenvironment{{quote}}{{\par\setlength{{\leftskip}}{{0pt}}\setlength{{\rightskip}}{{0pt}}\setlength{{\parindent}}{{2em}}}}{{\par}}

\begin{{document}}
\setcounter{{page}}{{1}}
\pagenumbering{{Roman}}

\begin{{center}}
{{{{\LARGE \heiti 基于动态倒残差和协同注意力的\\轻量级脑肿瘤检测网络}}}}
\end{{center}}

\linespread{{1.25}}

\centerline{{\heiti \Large 摘 要}}~{{}}\\
\par\indent {cn_abstract}\par
\noindent {{{{\heiti 关键词：}}}}脑肿瘤检测；YOLOv8；深度学习；轻量级模型；可视化系统

\newpage
\begin{{center}}
{{{{\LARGE \textbf{{A Lightweight Brain Tumor Detection Network with Dynamic Inverted Residuals and Synergistic Attention}} }}}}
\end{{center}}

\centerline{{\Large \textbf{{Abstract}}}}~{{}}\\
\par\indent {en_abstract}\par
\noindent \textbf{{Keywords:}} Brain Tumor Detection; YOLOv8; Deep Learning; Lightweight Model; Visualization System

\newpage
\tableofcontents
\newpage
\setcounter{{page}}{{1}}
\pagenumbering{{arabic}}

{body}
\end{{document}}
"""
    (OUT / "main.tex").write_text(main_tex, encoding="utf-8")

    latexmkrc = """$pdf_mode = 5;
$xelatex = 'xelatex -synctex=1 -interaction=nonstopmode %O %S';
"""
    (OUT / "latexmkrc").write_text(latexmkrc, encoding="utf-8")

    readme = """# Overleaf 导入说明

1. 在 Overleaf 新建项目，上传本文件夹压缩包或全部文件。
2. Menu -> Compiler 选择 XeLaTeX。
3. 主文件选择 `main.tex` 后编译。

项目由原 Word 论文转换而来，已包含汕大 LaTeX 模板样式文件、论文图片和 `latexmkrc`。如果 Overleaf 误用 pdfLaTeX，`latexmkrc` 会强制使用 XeLaTeX。
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")

    zip_path = WORK / "overleaf_project.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in OUT.rglob("*"):
            zf.write(path, path.relative_to(OUT))


if __name__ == "__main__":
    main()

"""Build the nine-page technical report from saved experimental evidence."""
import csv
import json
from pathlib import Path
from collections import defaultdict
from statistics import mean, median
from xml.sax.saxutils import escape
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs/experiments"
DEST=ROOT/"report/Technical_Report.pdf"
DEST.parent.mkdir(exist_ok=True)
W,H=612,792
M=40
CONTENT=W-2*M
navy=colors.HexColor("#17364A")
teal=colors.HexColor("#197D79")
muted=colors.HexColor("#536674")
gray=colors.HexColor("#EDF2F5")
orange=colors.HexColor("#AE5B1C")
body=ParagraphStyle("body",fontName="Helvetica",fontSize=10.6,leading=15,textColor=navy)
small=ParagraphStyle("small",fontName="Helvetica",fontSize=9.2,leading=13,textColor=muted)
c=canvas.Canvas(str(DEST),pagesize=(W,H))
c.setTitle("Robust Image Enhancement and Restoration System")
c.setAuthor("Ahmad Omar Nasrat Yaish; Husam Abdalnaser Bara")
page=0
y=0


def rows(name):
    with (OUT/name).open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))


def text(value,style=body,gap=6):
    global y
    p=Paragraph(value,style)
    _,height=p.wrap(CONTENT,760)
    if y-height<44:raise RuntimeError(f"Page {page} overflow writing paragraph")
    p.drawOn(c,M,y-height)
    y-=height+gap


def heading(value):
    global y
    c.setFillColor(teal);c.setFont("Helvetica-Bold",13)
    c.drawString(M,y-13,value)
    y-=22


def start(section,title,subtitle):
    global page,y
    page+=1
    c.setFillColor(navy)
    c.rect(0,H-40,W,40,fill=1,stroke=0)
    c.setFillColor(colors.white);c.setFont("Helvetica-Bold",9.5)
    c.drawString(M,H-25,"AN-NAJAH NATIONAL UNIVERSITY  |  COMPUTER ENGINEERING")
    c.setFont("Helvetica",9);c.drawRightString(W-M,H-25,"DIGITAL IMAGE PROCESSING")
    c.setFillColor(teal);c.setFont("Helvetica-Bold",11)
    c.drawString(M,H-66,section.upper())
    c.setFillColor(navy);c.setFont("Helvetica-Bold",23)
    c.drawString(M,H-94,title)
    y=H-108
    text(subtitle,small,10)


def end():
    c.setStrokeColor(colors.HexColor("#C8D4DA"));c.line(M,32,W-M,32)
    c.setFont("Helvetica",8.5);c.setFillColor(muted)
    c.drawString(M,19,"Technical report | Actual project dataset | Draft pending data provenance and student review")
    c.drawRightString(W-M,19,f"{page}/9")
    c.showPage()


def table(header,data,widths=None,fontsize=9):
    global y
    if widths is None:widths=[CONTENT/len(header)]*len(header)
    cellstyle=ParagraphStyle("cell",fontName="Helvetica",fontSize=fontsize,leading=fontsize+3,textColor=navy)
    headstyle=ParagraphStyle("head",fontName="Helvetica-Bold",fontSize=fontsize,leading=fontsize+3,textColor=colors.white)
    formatted=[[Paragraph(escape(str(v)),headstyle) for v in header]]
    formatted += [[Paragraph(escape(str(v)),cellstyle) for v in row] for row in data]
    t=Table(formatted,colWidths=widths,hAlign="LEFT",repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),navy),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,gray]),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LINEBELOW",(0,-1),(-1,-1),0.5,colors.HexColor("#C8D4DA")),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6)]))
    _,h=t.wrap(CONTENT,760)
    if y-h<44:raise RuntimeError(f"Page {page} overflow in table")
    t.drawOn(c,M,y-h);y-=h+10


def picture(file,maxheight,caption):
    global y
    with Image.open(file) as im:iw,ih=im.size
    scale=min(CONTENT/iw,maxheight/ih)
    w,h=iw*scale,ih*scale
    if y-h<44:raise RuntimeError(f"Page {page} image overflow")
    c.drawImage(str(file),M+(CONTENT-w)/2,y-h,w,h,mask="auto")
    y-=h+3
    text(caption,small,9)


def twopictures(left,right,maxheight,caption):
    global y
    width=(CONTENT-12)/2
    for path,x in [(left,M),(right,M+width+12)]:
        with Image.open(path) as im:iw,ih=im.size
        scale=min(width/iw,maxheight/ih)
        w,h=iw*scale,ih*scale
        c.drawImage(str(path),x+(width-w)/2,y-h,w,h,mask="auto")
    y-=maxheight+3
    text(caption,small,8)


def pick(data,**kwargs):
    return next(r for r in data if all(r[k]==str(v) for k,v in kwargs.items()))


def f(v,n=3):return f"{float(v):.{n}f}"


intens=rows("experiment1_summary.csv")
spatial=rows("experiment2_summary.csv")
freq=rows("experiment3_summary.csv")
orders=rows("experiment4_summary.csv")
tests=rows("experiment5_reference_scores.csv")
refchecks=rows("reference_comparison.csv")
cfg=json.loads((OUT/"frozen_pipeline.json").read_text())
source=list(csv.DictReader((ROOT/"data/source_manifest.csv").open(encoding="utf-8")))

start("01 / Engineering objective","Image enhancement & restoration",
      "Semester project technical report | Classical image processing | Python 3.12")
text("<b>Ahmad Omar Nasrat Yaish</b> | University ID: 12325699<br/><b>Husam Abdalnaser Bara</b> | University ID: 12323526",body,10)
text("<b>Objective.</b> Improve degraded grayscale images under varying noise and illumination, and measure where the processing helps or harms the image. The system targets documents and low-light scenes and includes other supplied subjects as comparison examples.")
heading("Dataset and fixed split")
splits=[]
for split in ("development","test"):
    subset=[r for r in source if r["split"]==split]
    splits.append([split.title(),len(subset),len({r["source_group"] for r in subset}),sum(r["clean_reference"]=="true" for r in subset)])
table(["Split","Source files","Distinct groups","Clean references"],splits,[152,120,135,125])
text("<b>Important limitation:</b> Two duplicate-source pairs (G04 and G23) are grouped rather than counted twice. Two licensed document sources bring the dataset to 32 files and 30 distinct source groups. Original supplied files remain unchanged; their provenance still needs confirmation. The existing ten-group test split remains fixed.")
heading("Controlled degradation design")
table(["Degradation","Fixed parameter"],[["Gaussian noise","Add zero-mean noise; sigma = 20"],["Salt-and-pepper","5% selection probability; 50% salt"],["Uneven illumination","Left-to-right factor 0.60 to 1.00"],["Gaussian blur","Pillow radius = 2 pixels"],["Low contrast (experiment 1)","0.45 x intensity + 70, rounded"]],[210,322])
text("Seed = SHA-256-derived value from base seed 20261210, source group and degradation name. Pair records include source, seed, parameters, split and dimensions. Experiments resize the reference proportionally to a maximum side of 512 px before generating a degraded pair; original full-resolution files are preserved.")
text("Individual contributions and AI assistance are documented in CONTRIBUTION_STATEMENT.md and on page 8.",small)
end()

start("02 / Engineering method","Analysis and independent algorithms","Representative image: Dark2.png, a supplied low-light development scene.")
analysis=next((ROOT/"outputs/analysis").glob("Dark2*/analysis.json"))
a=json.loads(analysis.read_text())
heading("Grayscale analysis")
text(f"Intensity range: {a['minimum']} to {a['maximum']} across {a['width']} x {a['height']} pixels. The histogram counts occurrences of each of 256 values; N4 uses horizontal and vertical neighbors, while N8 also includes diagonals. Adjacency additionally requires both pixels to belong to the chosen set V. Here V is the center value +/-15, clipped to 0-255.")
twopictures(analysis.parent/"histogram.png",analysis.parent/"neighborhood.png",145,
            "Histogram and actual central 3x3 neighborhood; coordinates are zero-based.")
heading("Core transformations")
table(["Operation","Method / invariant"],[
["Gamma","s = 255 (r / 255)^gamma; gamma = 1 is identity."],
["Contrast stretch","s = 255 (r - min) / (max - min); constant image unchanged."],
["Equalization","Manual histogram, cumulative distribution, subtract first occupied CDF, normalize to 0-255."],
["Spatial filters","Mean and Gaussian weighted convolution; median rank; replicate padding; float64 before rounding."],
["Frequency filters","FFT2, shift, circular mask, inverse shift, IFFT2; retain signed raw response."]],[145,387])
text(f"<b>Verification:</b> 15 unit tests passed. All {len(refchecks)} matched development-reference comparisons passed, including manual equalization and convolution versus OpenCV. Largest reported absolute error: {max(float(r['max_abs_error']) for r in refchecks):.2e}. The CLI and GUI use these same functions.")
end()

start("03 / Experiment 1","Intensity and histogram processing","Controlled low contrast and uneven illumination: four distinct development reference groups per condition.")
data=[]
for kind in ("low_contrast","uneven_illumination"):
    for method in ("baseline","gamma_0.5","gamma_1.0","gamma_2.0","contrast","equalize"):
        r=pick(intens,degradation=kind,method=method)
        data.append([kind.replace("_"," "),method,f(r["mean_psnr_db"],2),f(r["mean_ssim"])])
table(["Degradation","Method","Mean PSNR (dB)","Mean SSIM"],data,[157,139,122,114],9.2)
picture(OUT/"example_intensity_low_contrast.png",148,
        "G21 controlled low contrast: original degraded and all transformations with histograms on a common scale.")
text("Contrast stretch nearly reverses the chosen affine low-contrast distortion. For uneven illumination, the best average method is also contrast stretch in this small subset; it cannot spatially eliminate shadows. Gamma 0.5 may over-brighten and exaggerate noise; equalization may harm an already broad histogram. The result is degradation dependent.")
end()

start("04 / Experiment 2","Spatial filtering & edge retention","Mean, median and Gaussian smoothing under two noise types. Four clean development groups per parameter.")
data=[]
for method in ("mean","median","gaussian"):
    for n in (3,5,7):
        a1=next(r for r in spatial if r["degradation"]=="gaussian_noise" and r["method"]==method and json.loads(r["parameters"])["size"]==n)
        a2=next(r for r in spatial if r["degradation"]=="salt_and_pepper" and r["method"]==method and json.loads(r["parameters"])["size"]==n)
        data.append([method.title(),f"{n}x{n}",f(a1["mean_psnr_db"],2),f(a1["mean_ssim"]),f(a2["mean_psnr_db"],2),f(a2["mean_ssim"])])
table(["Filter","Kernel","Gaussian PSNR","Gaussian SSIM","S&P PSNR","S&P SSIM"],data,[96,62,94,94,93,93],8.9)
picture(OUT/"example_filters_salt_and_pepper.png",193,"G21 comparison: clean, degraded, 3x3 spatial outputs, and ideal low-pass outputs.")
text("Median 3x3 is best for salt-and-pepper noise (mean SSIM 0.853). Gaussian 3x3, sigma 0.8, has the highest Gaussian-noise SSIM (0.721). Enlarging the median kernel loses detail; Gaussian size and sigma were varied together (0.8, 1.2, 1.6). Mean convolution uses equal weights, median chooses the rank, Gaussian emphasizes the center.")
end()

start("05 / Experiment 3","Spatial vs. frequency domain","Ideal circular LPF cutoff ratio = radius / min(height, width). High-pass uses the complementary mask.")
data=[]
for m,k in [("mean",{"size":3}),("gaussian",{"sigma":0.8,"size":3})]+[("lowpass",{"cutoff":v}) for v in (.05,.1,.2)]:
    r=next(r for r in freq if r["degradation"]=="gaussian_noise" and r["method"]==m and json.loads(r["parameters"])==k)
    data.append([m, str(k).replace("'","").replace("{","").replace("}",""),f(r["mean_psnr_db"],2),f(r["mean_ssim"]),f(r["median_runtime_ms"],2)])
table(["Method","Parameters","PSNR (dB)","SSIM","Time (ms)"],data,[100,168,85,85,94])
picture(OUT/"spectra/lowpass_0.10/spectrum.png",112,"Centered log magnitude, circular pass mask, and filtered spectrum at cutoff 0.10 (same magnitude scale).")
twopictures(OUT/"spectra/highpass_0.10/result.png",OUT/"ringing.png",125,
    "Left: signed high-pass visualization centered at midgray. Right: raw ideal low-pass response along an abrupt step, showing ringing and overshoot.")
text("Ideal low-pass at 0.05 removes more detail; 0.20 retains more information and gives better measured Gaussian-noise SSIM here. Sharp spectral cutoff causes spatial oscillations. High-pass emphasizes edges and also noise; a constant image returns approximately zero. FFT processing retains raw negative/positive values before display clipping. Timing covers processing, excludes reading/writing and visualization.")
end()

start("06 / Experiment 4","Order selection & frozen pipeline","All three candidate orders contain the same operations and settings; only ordering changes.")
text("Fixed parameters: median 3x3; Gaussian 3x3, sigma 0.8; gamma 0.5. Each order was applied to 20 controlled development pairs (4 sources x 5 degradation types). No held-out scores were used to select the sequence.")
labels={"A":"Median > Gaussian > Gamma","B":"Gamma > Median > Gaussian","C":"Median > Gamma > Gaussian","baseline":"No processing"}
table(["Order","Sequence","PSNR (dB)","SSIM","Median ms"],[
    [r["method"],labels[r["method"]],f(r["mean_psnr_db"],2),f(r["mean_ssim"]),f(r["median_runtime_ms"],2)] for r in orders],
    [61,218,87,83,83])
heading(f"Selected fixed pipeline: {cfg['selected_order']}")
text("Gamma 0.5 > Median 3x3 > Gaussian 3x3 (sigma 0.8). B and C tie exactly because a nondecreasing intensity mapping commutes with the median rank on these inputs; B wins the stable tie ordering. This is the highest SSIM among the three planned sequences, but <b>the identity baseline scores higher overall</b>. The expanded development set independently retained the original settings and order. The sequence is a trade-off, not proof of universal improvement.")
picture(OUT/"example_orders.png",212,"G21 reference/degraded uneven illumination and the outputs from orders A, B and C.")
text("The complete frozen configuration (including source manifest hash) is saved in outputs/experiments/frozen_pipeline.json. Test execution recorded its SHA-256. All individual filters remain selectable so a suitable operation can be chosen for known degradations; do not retune the frozen result on held-out images.")
end()

start("07 / Experiment 5","Held-out quantitative evaluation","Fixed order B evaluated on four clean held-out references (20 controlled variants). Six additional test groups have no clean reference.")
groups=defaultdict(list)
for r in tests:groups[r["degradation"]].append(r)
cols=("input_psnr_db","output_psnr_db","input_ssim","output_ssim","median_runtime_ms")
def summarize(rs):
    return [f(mean(float(r[k]) for r in rs),2 if ("psnr" in k or "ms" in k) else 3) for k in cols]
data=[[k.replace("_"," "),*summarize(v)] for k,v in sorted(groups.items())]+[["Overall",*summarize(tests)]]
table(["Degradation","In PSNR","Out PSNR","In SSIM","Out SSIM","Mean ms"],data,[140,78,78,78,78,80])
picture(OUT/"evaluation/G17/salt_and_pepper/comparison.png",124,"Held-out G17: reference, generated salt-and-pepper degradation, and final fixed pipeline output.")
wins=sum(float(r["output_ssim"])>float(r["input_ssim"]) for r in tests)
text(f"The pipeline increases SSIM in {wins}/{len(tests)} paired cases. Average Gaussian-noise and salt-and-pepper SSIM improve, but the global gamma and smoothing lower average SSIM and PSNR overall. Blur and low contrast degrade further; no motion deconvolution was implemented. PSNR emphasizes pixel fidelity while SSIM emphasizes structure, luminance and contrast.")
heading("Timing and validity")
text("PSNR and SSIM use data_range=255 and the exact matched working-resolution clean reference. Individual processing runtime is the median of three runs; the table gives the mean of those per-case medians. All 10 held-out groups are included, but 20 paired variants are not 20 independent source images. The small development subset generalizes imperfectly. This repeats the previous fixed test after expanding development; it is not newly blind, and no test scores informed settings.")
end()

start("08 / Findings & reproducibility","Qualitative failures and next steps","Six supplied held-out examples without a clean reference. No fabricated reference-based metric.")
review=rows("visual_review.csv")
table(["Group","Observed illumination/readability","Observed detail / failure"],[
    [r["group"],r["illumination_and_readability"],r["detail_and_edges"]] for r in review],[57,237,238],9)
twopictures(OUT/"evaluation/G01/unreferenced/comparison.png",OUT/"evaluation/G25/unreferenced/comparison.png",127,
            "G01: useful partial brightening. G25: shadow persists and letters soften despite brightening.")
text("<b>Conclusion:</b> verified classical algorithms and comparative evidence are reproducible; the fixed enhancement order is not robust to all conditions. A selectively chosen denoiser or contrast operation is preferable for particular degradations. Do not select new settings from the held-out set.")
heading("Reproduction and submission checklist")
text("Run <font name='Courier'>python -m unittest tools.verify_image_analysis tools.verify_algorithms</font>, then <font name='Courier'>python -m tools.run_experiments</font>; use <font name='Courier'>python app.py</font> for Tkinter or the documented CLI. The dataset, CSVs, original GitHub history, frozen configuration and output images support verification. Before submission: confirm the original supplied image provenance, test the graphical window on the target laptop, and review the recorded individual contributions. Two new source images and their license details are included.",small)
text("<b>AI disclosure:</b> ChatGPT assisted with code review, missing algorithms, tests, experiments, GUI, documentation, source-image selection and report drafting. Both students used AI assistance: Husam for the initial dataset, analysis and intensity work (as reported by the team), and Ahmad for the continuation, experiments, interface and report. Both students must verify, reproduce and defend their work. See CONTRIBUTION_STATEMENT.md. Sources: supplied semester project brief and repository commit ec95e9b (github.com/husambara/Image-Project-); exact numerical evidence: outputs/experiments/*.csv.",small)
end()

start("09 / Added document sources","Completing the image dataset","Two independent source images added to development only; neither is a generated degradation.")
heading("G29 | Clean printed reference")
doc=ROOT/"data/source_images/document_historical_scan.png"
pair=OUT/"pairs/development/G29"
twopictures(doc,pair/"gaussian_noise.png",215,
    "Left: source-binarized historical page (1640 x 2856). Right: Gaussian-noise working-resolution variant, generated with sigma 20.")
text("Origin: Mannheim University Library digitized page, distributed by kba/ocr-fileformat-samples under the repository CC0-1.0 license. The original file bytes are preserved. Full source and metadata links: DATASET_AUDIT.md.",small)
heading("G30 | Unreferenced handwritten text")
picture(ROOT/"data/source_images/document_handwritten_text.png",125,
        "Original public-domain text photograph, 448 x 172. Perspective and uneven lighting remain in the source.")
text("Origin: scikit-image data.text(), original Wikipedia Corner.png, public domain as documented by scikit-image. No clean counterpart; only visual or non-reference statistics are reported. Source PNG is unchanged.",small)
text("These two additions meet the distinct-source count without changing the original test groups. Low-light images and other general scenes remain in the dataset. Provenance of the original supplied files must still be confirmed.",small)
end()
c.save()
print(DEST)

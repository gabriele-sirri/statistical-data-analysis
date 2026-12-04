"""Figures of the Lab 4 slides, drawn with RooFit (RooPlot), RooStats and ROOT in their default style.
Run from this folder:  python make_lab4_figures.py     Output: lab4_*.png in this folder
The model is the one of the Lab 4 exercise (course/lab4/exercise.ipynb), with a fixed seed."""
import ROOT
from ROOT import RooFit as RF
ROOT.gROOT.SetBatch(True); ROOT.gErrorIgnoreLevel = ROOT.kWarning; ROOT.gStyle.SetOptStat(0)
ROOT.RooMsgService.instance().getStream(0).minLevel = RF.WARNING
ROOT.RooMsgService.instance().setGlobalKillBelow(RF.WARNING)
ROOT.RooRandom.randomGenerator().SetSeed(4)
OUT = ""
keep = []

# ---------- the model of the exercise: SR (signal + background) and CR (background count), physical nuisance parameters
m = ROOT.RooRealVar("m", "m [GeV]", 100.0, 160.0); m.setBins(30)
mu    = ROOT.RooRealVar("mu", "#mu", 1.0, 0.0, 5.0)
kb    = ROOT.RooRealVar("kb", "k_{b}", 1.0, 0.1, 3.0)
eps   = ROOT.RooRealVar("eps", "#epsilon", 1.0, 0.5, 1.5)
slope = ROOT.RooRealVar("slope", "#lambda", -0.030, -0.06, 0.0)
mean  = ROOT.RooRealVar("mean", "mean", 125.0)
width = ROOT.RooRealVar("width", "width", 3.0)

nsig = ROOT.RooFormulaVar("nsig", "@0*100.0*@1", ROOT.RooArgList(mu, eps))
nbkg = ROOT.RooFormulaVar("nbkg", "@0*2000.0", ROOT.RooArgList(kb))
sig  = ROOT.RooGaussian("sig", "sig", m, mean, width)
bkg  = ROOT.RooExponential("bkg", "bkg", m, slope)
model_sr = ROOT.RooAddPdf("model_sr", "model_sr", ROOT.RooArgList(sig, bkg), ROOT.RooArgList(nsig, nbkg))

flat = ROOT.RooUniform("flat", "flat", m)
ncr  = ROOT.RooFormulaVar("ncr", "@0*500.0", ROOT.RooArgList(kb))
model_cr = ROOT.RooAddPdf("model_cr", "model_cr", ROOT.RooArgList(flat), ROOT.RooArgList(ncr))

glob_eps   = ROOT.RooRealVar("glob_eps", "glob_eps", 1.0, 0.0, 2.0); glob_eps.setConstant(True)
glob_slope = ROOT.RooRealVar("glob_slope", "glob_slope", -0.030, -0.1, 0.0); glob_slope.setConstant(True)
sigma_eps   = ROOT.RooRealVar("sigma_eps", "sigma_eps", 0.10)
sigma_slope = ROOT.RooRealVar("sigma_slope", "sigma_slope", 0.005)
constr_eps   = ROOT.RooGaussian("constr_eps", "constr_eps", glob_eps, eps, sigma_eps)
constr_slope = ROOT.RooGaussian("constr_slope", "constr_slope", glob_slope, slope, sigma_slope)

cat = ROOT.RooCategory("chan", "chan"); cat.defineType("SR"); cat.defineType("CR")
model_sr_c = ROOT.RooProdPdf("model_sr_c", "model_sr_c", ROOT.RooArgList(model_sr, constr_eps, constr_slope))
pdf = ROOT.RooSimultaneous("pdf", "pdf", cat)
pdf.addPdf(model_sr_c, "SR"); pdf.addPdf(model_cr, "CR")
glob = ROOT.RooArgSet(glob_eps, glob_slope)

data_sr = model_sr.generate(ROOT.RooArgSet(m), RF.Extended(True))
data_cr = model_cr.generate(ROOT.RooArgSet(m), RF.Extended(True))
data = ROOT.RooDataSet("data", "data", ROOT.RooArgSet(m), RF.Index(cat),
                       RF.Import("SR", data_sr), RF.Import("CR", data_cr))
pdf.fitTo(data, RF.GlobalObservables(glob), RF.PrintLevel(-1))

# ---------- Figure 1 (Talk A): the signal region, data and fitted model
c1 = ROOT.TCanvas("c1", "SR", 800, 550)
frame = m.frame(RF.Bins(30), RF.Title("signal region"))
data.plotOn(frame, RF.Cut("chan==chan::SR"), RF.Name("data"))
pdf.plotOn(frame, RF.Slice(cat, "SR"), RF.ProjWData(ROOT.RooArgSet(cat), data), RF.Name("total"))
pdf.plotOn(frame, RF.Slice(cat, "SR"), RF.ProjWData(ROOT.RooArgSet(cat), data), RF.Components("bkg"),
           RF.LineColor(ROOT.kRed), RF.LineStyle(ROOT.kDashed), RF.Name("background"))
frame.Draw()
leg = ROOT.TLegend(0.60, 0.68, 0.93, 0.87); leg.SetBorderSize(0); leg.SetFillStyle(0); leg.SetTextSize(0.04)
leg.AddEntry(frame.findObject("data"), "data", "PE")
leg.AddEntry(frame.findObject("total"), "signal + background", "L")
leg.AddEntry(frame.findObject("background"), "background", "L"); leg.Draw()
c1.SaveAs(OUT + "lab4_sr_model.png")

# ---------- Figure 2 (Talk C): OverallSys (signal rate) against HistoSys (background shape), templates at alpha = 0, +1, -1
mu.setVal(1.0); kb.setVal(1.0); eps.setVal(1.0); slope.setVal(-0.030)
obs = ROOT.RooArgSet(m)

def template(p, n, name):
    h = p.generateBinned(obs, n, RF.ExpectedData(True)).createHistogram(name, m)
    h.SetDirectory(0); keep.append(h)
    return h

s_nom = template(sig, 100.0, "s_nom"); s_up = template(sig, 110.0, "s_up"); s_dn = template(sig, 90.0, "s_dn")
b_nom = template(bkg, 2000.0, "b_nom")
slope.setVal(-0.030 + 0.005); b_up = template(bkg, 2000.0, "b_up")
slope.setVal(-0.030 - 0.005); b_dn = template(bkg, 2000.0, "b_dn")
slope.setVal(-0.030)

c2 = ROOT.TCanvas("c2", "modifiers", 1200, 650)
panels = [("OverallSys: signal rate, #epsilon = 1 #pm 0.10", s_nom, s_up, s_dn, 0.0),
          ("HistoSys: background shape, #lambda = #lambda_{0} #pm #sigma_{#lambda}", b_nom, b_up, b_dn, 0.5)]
for title, h0, hu, hd, x0 in panels:
    c2.cd()
    top = ROOT.TPad("top_" + h0.GetName(), "", x0, 0.32, x0 + 0.5, 1.0); top.SetBottomMargin(0.02); top.Draw()
    bot = ROOT.TPad("bot_" + h0.GetName(), "", x0, 0.0, x0 + 0.5, 0.32); bot.SetTopMargin(0.02); bot.SetBottomMargin(0.30); bot.Draw()
    keep.extend([top, bot])
    top.cd()
    h0.SetTitle(title + ";;expected events / bin"); h0.SetLineColor(ROOT.kBlue); h0.SetLineWidth(2)
    hu.SetLineColor(ROOT.kRed); hu.SetLineStyle(ROOT.kDashed); hu.SetLineWidth(2)
    hd.SetLineColor(ROOT.kRed); hd.SetLineStyle(ROOT.kDotted); hd.SetLineWidth(2)
    h0.SetMaximum(1.25 * max(h0.GetMaximum(), hu.GetMaximum(), hd.GetMaximum())); h0.SetMinimum(0.0)
    h0.GetXaxis().SetLabelSize(0)
    h0.Draw("HIST"); hu.Draw("HIST SAME"); hd.Draw("HIST SAME")
    lg = ROOT.TLegend(0.58, 0.66, 0.93, 0.87); lg.SetBorderSize(0); lg.SetFillStyle(0); lg.SetTextSize(0.045)
    lg.AddEntry(h0, "nominal, #alpha = 0", "L"); lg.AddEntry(hu, "up, #alpha = +1", "L"); lg.AddEntry(hd, "down, #alpha = -1", "L")
    lg.Draw(); keep.append(lg)
    bot.cd()
    ru = hu.Clone(hu.GetName() + "_ratio"); ru.Divide(h0)
    rd = hd.Clone(hd.GetName() + "_ratio"); rd.Divide(h0)
    keep.extend([ru, rd])
    ru.SetTitle(";m [GeV];variation / nominal"); ru.SetMinimum(0.75); ru.SetMaximum(1.25)
    for r in (ru,):
        r.GetYaxis().SetNdivisions(505); r.GetYaxis().SetTitleSize(0.10); r.GetYaxis().SetTitleOffset(0.45)
        r.GetYaxis().SetLabelSize(0.09); r.GetXaxis().SetTitleSize(0.11); r.GetXaxis().SetLabelSize(0.09)
    ru.Draw("HIST"); rd.Draw("HIST SAME")
    one = ROOT.TLine(100.0, 1.0, 160.0, 1.0); one.SetLineColor(ROOT.kBlue); one.Draw(); keep.append(one)
c2.SaveAs(OUT + "lab4_modifiers.png")

# ---------- Figure 3 (Talk B / Hands-on B): the CLs scan of the analytic model, observed and expected with bands
ws = ROOT.RooWorkspace("ws")
ws.Import(pdf); ws.Import(data)
mc = ROOT.RooStats.ModelConfig("mc", ws)
mc.SetPdf(ws.pdf("pdf"))
mc.SetParametersOfInterest(ROOT.RooArgSet(ws.var("mu")))
mc.SetNuisanceParameters(ROOT.RooArgSet(ws.var("kb"), ws.var("eps"), ws.var("slope")))
mc.SetObservables(ROOT.RooArgSet(ws.var("m"), ws.cat("chan")))
mc.SetGlobalObservables(ROOT.RooArgSet(ws.var("glob_eps"), ws.var("glob_slope")))
mu_ws = ws.var("mu")
mu_ws.setVal(1.0); mc.SetSnapshot(ROOT.RooArgSet(mu_ws))
mc_b = mc.Clone("mc_b")
mu_ws.setVal(0.0); mc_b.SetSnapshot(ROOT.RooArgSet(mu_ws))
mu_ws.setVal(1.0)

ac_cls = ROOT.RooStats.AsymptoticCalculator(ws.data("data"), mc_b, mc)    # (data, alternative = B, null = S+B)
ac_cls.SetOneSided(True)
inv = ROOT.RooStats.HypoTestInverter(ac_cls)
inv.SetConfidenceLevel(0.95); inv.UseCLs(True); inv.SetFixedScan(30, 0.0, 3.0)
r = inv.GetInterval()
print("CLs limit: observed %.2f, expected %.2f" % (r.UpperLimit(), r.GetExpectedUpperLimit(0)))

c3 = ROOT.TCanvas("c3", "CLs", 800, 550)
plot = ROOT.RooStats.HypoTestInverterPlot("cls", "CL_{s} scan of the analytic model", r)
plot.Draw("2CL")
c3.SaveAs(OUT + "lab4_cls_scan.png")

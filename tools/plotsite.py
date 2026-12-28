#!/usr/bin/env python3
"""Draw the plots of the GPS example pages from the exgps ROOT files.

Same histograms as plotfiles.py in exgps/macros, but one picture per histogram,
with axis titles and one colour scale. For test35 to test37 it also draws the
biased and unbiased spectra on top of each other, as plot_2_files() does.

    python3 plotsite.py <folder with testNN.root> <output folder>
"""
import sys
import os
from array import array
import ROOT

ROOT.gROOT.SetBatch(True)
ROOT.gErrorIgnoreLevel = ROOT.kWarning
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

INK = ROOT.TColor.GetColor('#33475b')
BLUE = ROOT.TColor.GetColor('#1f7fc4')
FILL = ROOT.TColor.GetColor('#a9d7f3')
ORANGE = ROOT.TColor.GetColor('#e0560b')

# one hue, light to dark
hexes = ['#b5def5', '#6fb9e6', '#2f8fd0', '#1763a6', '#0b2f5c']
rgb = [[int(h[i:i + 2], 16) / 255 for h in hexes] for i in (1, 3, 5)]
ROOT.TColor.CreateGradientColorTable(5, array('d', [0, .25, .5, .75, 1]),
                                     *[array('d', c) for c in rgb], 64)
ROOT.gStyle.SetNumberContours(64)
ROOT.gStyle.SetOptStat(0)
ROOT.gStyle.SetOptTitle(0)
ROOT.gStyle.SetLineScalePS(1)
ROOT.TGaxis.SetMaxDigits(4)

TITLES = {
    'h1.1': ('Kinetic energy', 'Primaries per bin'),
    'h1.2': ('Distance from the origin', 'Vertex density dN/dV (a.u.)'),
    'h1.3': ('cos #theta', 'Primaries per bin'),
    'h1.4': ('#phi', 'Primaries per bin'),
    'h2.1': ('x', 'y'),
    'h2.2': ('y', 'z'),
    'h2.3': ('z', 'x'),
    'h2.4': ('#phi', 'cos #theta'),
    'h2.5': ('#phi', '#theta'),
}


def unit(axis):
    u = axis.GetTitle().strip(' []')
    return '' if u in ('', 'none') else ' [' + u + ']'


def canvas(two_d):
    c = ROOT.TCanvas('c', '', 1000, 760)
    c.SetLeftMargin(.15)
    c.SetRightMargin(.15 if two_d else .05)
    c.SetTopMargin(.06)
    c.SetBottomMargin(.15)
    c.SetFrameLineColor(INK)
    c.SetTicks(1, 1)
    return c


def style(h, xt, yt):
    for a, t, off in ((h.GetXaxis(), xt, 1.15), (h.GetYaxis(), yt, 1.4)):
        a.SetTitle(t)
        a.CenterTitle()
        a.SetTitleOffset(off)
        a.SetTitleSize(.052)
        a.SetLabelSize(.045)
        a.SetTitleFont(42)
        a.SetLabelFont(42)
        a.SetTitleColor(INK)
        a.SetLabelColor(INK)
        a.SetAxisColor(INK)
        a.SetNdivisions(506)


def plot_histograms(root_file, name):
    f = ROOT.TFile(root_file)
    for key, (xt, yt) in TITLES.items():
        h = f.Get('histo/' + key)
        if not h or not h.GetEntries():
            continue
        two_d = h.InheritsFrom('TH2')
        c = canvas(two_d)
        style(h, xt + unit(h.GetXaxis()), yt + (unit(h.GetYaxis()) if two_d else ''))
        if two_d:
            h.SetMinimum(0)
            h.GetZaxis().SetLabelSize(.036)
            h.GetZaxis().SetLabelFont(42)
            h.GetZaxis().SetLabelColor(INK)
            h.GetZaxis().SetAxisColor(INK)
            h.SetContour(64)
            h.Draw('COLZ')
        else:
            h.SetLineColor(BLUE)
            h.SetLineWidth(3)
            h.SetFillColor(FILL)
            if key == 'h1.1' and h.GetXaxis().GetXmax() > 100 and h.GetXaxis().GetXmin() == 0:
                c.SetLogy()
                h.SetMinimum(.5)
            else:
                h.SetMinimum(0)
            h.Draw('HIST')
        c.RedrawAxis()
        c.Print('%s/%s_%s.png' % (out, name, key.replace('.', '')))
        c.Close()
    f.Close()


def plot_biasing(name):
    """Unbiased run (a) and weighted, biased run (b) of the same source."""
    edges = array('d', [10 ** (-2 + .1 * i) for i in range(41)])
    hs = []
    for part in 'ab':
        f = ROOT.TFile('%s/%s%s.root' % (src, name, part))
        h = ROOT.TH1D(part, '', 40, edges)
        h.SetDirectory(0)
        h.Sumw2()
        for e in f.Get('ntuple/101'):
            h.Fill(e.Ekin, e.weight)
        f.Close()
        hs.append(h)
    a, b = hs
    c = canvas(False)
    c.SetLogx()
    c.SetLogy()
    style(b, 'Kinetic energy [MeV]', 'Weighted primaries per bin')
    top = max(a.GetMaximum(), b.GetMaximum())
    b.SetMaximum(top * 4)
    b.SetMinimum(max(top * 1e-7, .02))
    b.GetXaxis().SetTitleOffset(1.25)
    a.SetLineColor(BLUE)
    a.SetLineWidth(3)
    a.SetFillColor(FILL)
    b.SetLineColor(ORANGE)
    b.SetMarkerColor(ORANGE)
    b.SetLineWidth(3)
    b.SetMarkerStyle(20)
    b.SetMarkerSize(1.5)
    b.Draw('E1')
    a.Draw('HIST SAME')
    b.Draw('E1 SAME')
    # name the runs outside the plot area
    c.SetTopMargin(.12)
    lg = ROOT.TLegend(.15, .89, .95, .97)
    lg.SetNColumns(2)
    lg.SetBorderSize(0)
    lg.SetFillStyle(0)
    lg.SetTextFont(42)
    lg.SetTextSize(.04)
    lg.SetTextColor(INK)
    lg.AddEntry(a, 'Unbiased (first run)', 'f')
    lg.AddEntry(b, 'Biased, weighted (second run)', 'pe')
    lg.Draw()
    c.RedrawAxis()
    c.Print('%s/%s_bias.png' % (out, name))
    c.Close()


for i in range(1, 39):
    name = 'test%02d' % i
    if i in (35, 36, 37):
        plot_histograms('%s/%sa.root' % (src, name), name)
        plot_biasing(name)
    else:
        plot_histograms('%s/%s.root' % (src, name), name)

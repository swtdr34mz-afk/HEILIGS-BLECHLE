/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HEILIGS BLECHLE) */
/* The night: eight bells in the front of a gothic machine above a dark city. A bell glows from its throat as hard as it is blown, the
 * windows of the city follow. Below it the front. All parts are rendered 3D models (tools/design), this code only turns and lights them. */
#pragma once
#include "../common/SwtdPicture.h"
#include "PluginProcessor.h"
#include "Pictures.h"
#include "SwtdKofi.h"
#include "SwtdHelp.h"
#include "SwtdWelcome.h"
#include "SectionZoom.h"

namespace hb_ui {
class Panel;
class Control : public juce::Component      /* a knob */
{
public:
    Control(Panel &p, int param);
    void paint(juce::Graphics &) override;
    bool hitTest(int, int) override;
    void mouseDown(const juce::MouseEvent &) override;
    void mouseDrag(const juce::MouseEvent &) override;
    void mouseUp(const juce::MouseEvent &) override;
    void mouseDoubleClick(const juce::MouseEvent &) override;
    void mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &) override;
    void mouseEnter(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    const int param; float drawn = -1;
private:
    void wear(int size);
    Panel &panel; float start = 0; bool open = false; const float shade; juce::Image made; int madeFor = 0;
};
class Fader : public Control        /* one of the ENSEMBLE's: the cap, its scale, a meter beside it */
{
public:
    Fader(Panel &p, int which);
    void paint(juce::Graphics &) override;
    bool hitTest(int, int) override;
    void tick(float dt);
    static constexpr int TOP = 246, BOTTOM = 472; static int x(int which) { return 175 + 350 * which; }
private:
    float at() const; const int which; Panel &panel; float meter = 0, meterShown = -1;
};
class Pearl : public juce::Component        /* a button of mother of pearl, lit from within */
{
public:
    Pearl(Panel &p, int param, int value, juce::Point<int> at, juce::Rectangle<int> area);
    void paint(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
    bool on() const; void tick(float dt);
    const int param, value;
private:
    Panel &panel; const juce::Point<int> centre; float glow = -1, shown = -1;
};
class City : public juce::Component         /* the window: the bells, their light */
{
public:
    explicit City(Panel &);
    void paint(juce::Graphics &) override;
    void mouseMove(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void step(float dt);
    void fit(int w, int h);
    static int who(juce::Point<int>);        /* the instrument there, -1: none */
    float light(int i) const { return glow[i]; }
    enum { BELLS = 8 };
    void mixer(bool open); bool mixing() const { return mix; }      /* the ENSEMBLE's mixer in place of the city */
    static juce::Rectangle<int> tab() { return { 654, 543, 92, 24 }; }
    juce::OwnedArray<Fader> faders;
private:
    void bell(juce::Graphics &, int i, juce::Point<float> at, float r, bool halo); void tabPaint(juce::Graphics &);
    Panel &panel; bool mix = false, tabOver = false, tabThere = false; juce::Image night, deck; float glow[BELLS] {}, shown[BELLS] {}, dim[BELLS] {}, dimShown[BELLS] {}, town = 0, townShown = -1; int hover = -1; bool first = true;
};
class Breath : public swtd::BreathKey      /* what blows the instruments: its name in the line along the foot of the panel, which lights up as far as the breath that comes in */
{
public:
    explicit Breath(Panel &);
private:
    void draw(juce::Graphics &, const juce::String &says, float level, bool over) override;
    Panel &panel;
};
class Help : public swtd::HelpButton
{
public:
    using swtd::HelpButton::HelpButton;
    void paint(juce::Graphics &) override;
};
class Panel : public juce::Component, private juce::Timer
{
public:
    static constexpr int W = 1500, H = 960;
    explicit Panel(BlechleProcessor &);
    void paint(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void step(int dir);
    void askName();
    juce::String at(juce::Point<int>) const;
    juce::String soundName() const { const int in = juce::roundToInt(proc.value(hbp::INST)); if (in != proc.soundInst) return hbp::instName(in); const auto u = proc.userName(); return u.isNotEmpty() ? u : proc.getProgramName(proc.program); }
    void fit(double scale, double near = 0);     /* near: the size under a section zoom, 0: none */
    static std::vector<szoom::Section> sections();
    void show(int p); void say(const juce::String &t, double ms = 1300);
    void choose(int inst);                  /* the same again: back to the solo instrument */
    void tick(float dt);
    BlechleProcessor &proc;
    juce::OwnedArray<Control> controls; juce::OwnedArray<Pearl> pearls;
    City window;
    Breath blows;
    swtd::KofiButton kofi; Help help { "heiligs-blechle" };
    struct Look { juce::Image back; std::vector<juce::Image> knob; int knobSize = 0; double px = 0; };      /* the front, made for one size */
    const Look &look() const { return zoomed && closer.px > 0 ? closer : plain; }
    juce::Image tag, caps; void repaintDisplay(int p); juce::Typeface::Ptr face;
private:
    static void make(Look &, double s);
    Look plain, closer; bool zoomed = false;
    void timerCallback() override;
    void menu(); void done(bool keep);
    juce::TextEditor entry; int shown = -1, lastSolo = hb::flow::TPT; juce::String seen, note; double noteEnd = 0, last = 0;
};
}
class BlechleEditor : public juce::AudioProcessorEditor, private juce::Timer
{
public:
    explicit BlechleEditor(BlechleProcessor &);
    ~BlechleEditor() override;
    void paint(juce::Graphics &g) override { g.fillAll(juce::Colour(0xff0b0a0a)); }
    void resized() override;
    void sharp() { stopTimer(); timerCallback(); timerCallback(); }
    hb_ui::Panel panel;
    szoom::Driver zoom;                      /* (after the panel: gone before it) */
    juce::Component *welcomeCard() const { return card.get(); }
private:
    void timerCallback() override;
    std::unique_ptr<swtd::Tips> tips; std::unique_ptr<swtd::ValueEntry> values; std::unique_ptr<welcome::Card> card;
    double wanted() const;
    BlechleProcessor &proc; bool ready = false; double nearBefore = 0;
    swtd::SoftWindow softWindow { *this };      /* Windows: drawn in software (SwtdPicture.h) */
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(BlechleEditor)
};

/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HEILIGS BLECHLE) */
/* The player's own sounds: one small file each, in Documents/swtdr34mz/HEILIGS BLECHLE/Presets (they stay through every update). VOLUME and MPE are not part of a sound. */
#pragma once
#include "PluginProcessor.h"
#include "SwtdFolder.h"

namespace userpresets {
inline juce::File folder()
{
    const juce::File now = swtd::folder::of("HEILIGS BLECHLE").getChildFile("Presets");
    return now;
}
inline juce::File file(const juce::String &name) { return folder().getChildFile(name + ".blechle"); }
inline juce::StringArray names()
{
    juce::StringArray n; for (auto &f : folder().findChildFiles(juce::File::findFiles, false, "*.blechle")) n.add(f.getFileNameWithoutExtension());
    n.sortNatural(); return n;
}
/* returns the name it was kept under, empty if it could not be written; over = this one may be replaced */
inline juce::String save(BlechleProcessor &p, juce::String name, const juce::String &over)
{
    name = juce::File::createLegalFileName(name.trim()).trim().substring(0, 24).trimCharactersAtEnd(". ").toUpperCase(); if (name.isEmpty()) return {};
    juce::String n = name; for (int i = 2; n != over && file(n).exists(); i++) n = name + " " + juce::String(i);
    juce::XmlElement x("BLECHLE"); x.setAttribute("format", 1);
    for (int i = 0; i < hbp::NPARAM; i++) if (hbp::ofTheSound(i)) x.setAttribute(hbp::DEF[i].id, (double)p.value(i));
    if (!folder().createDirectory() || !x.writeTo(file(n))) return {};
    p.setUserName(n); p.soundInst = juce::roundToInt(p.value(hbp::INST)); return n;
}
inline bool load(BlechleProcessor &p, const juce::String &name)
{
    const auto x = juce::parseXML(file(name)); if (x == nullptr || !x->hasTagName("BLECHLE")) return false;
    for (int i = 0; i < hbp::NPARAM; i++) if (hbp::ofTheSound(i)) { auto *q = p.param(i); double v = x->getDoubleAttribute(hbp::DEF[i].id, hbp::DEF[i].def); if (!std::isfinite(v)) v = hbp::DEF[i].def; q->setValueNotifyingHost(q->convertTo0to1(juce::jlimit(hbp::DEF[i].lo, hbp::DEF[i].hi, (float)v))); }
    p.setUserName(name); p.soundInst = juce::roundToInt(p.value(hbp::INST)); return true;
}
}

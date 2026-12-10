#!/usr/bin/env python3
"""Assemble template.canvas.tsx = imports + paper-kit.tsx + template_body.tsx (a canvas is ONE file, so the kit is pasted in)."""
import os
d = os.path.dirname(os.path.abspath(__file__))
imports = '''import {
  Page, Section, Text, Callout, Table, Image, LinkCards, CodeBlock, Properties, Rows, useState, useEffect, useGrokTheme, type CSSProperties,
} from "grok/canvas";
import { useState as dfUseState, useEffect as dfUseEffect, useMemo as dfUseMemo, useRef as dfUseRef, useGrokTheme as dfUseTheme, type KeyboardEvent as DfKeyEvent, type MouseEvent as DfMouseEvent, type ReactNode as DfReact, type CSSProperties as DfCSS } from "grok/canvas";

'''
out = imports + open(d + "/paper-kit.tsx").read() + "\n" + open(d + "/template_body.tsx").read()
open(d + "/template.canvas.tsx", "w").write(out); print("wrote template.canvas.tsx", len(out.split("\n")), "lines")

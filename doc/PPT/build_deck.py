"""Build a native-shape, editable 17-slide ASF dissertation presentation."""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
PPT_DIR = ROOT / "doc" / "PPT"
SOURCE = PPT_DIR / "InitialDraft.pptx"
OUTPUT = PPT_DIR / "Agent_Skill_Foundry_KSOU_Dissertation.pptx"
HERO = PPT_DIR / "asf_lifecycle_illustration.png"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
for prefix, uri in (("a", NS_A), ("p", NS_P), ("r", NS_R)):
    ET.register_namespace(prefix, uri)

def q(ns, tag):
    return f"{{{ns}}}{tag}"

def emu(inches):
    return round(inches * 914400)

COL = {
    "navy": "171E2E", "cream": "F6F4EF", "ink": "252A33", "muted": "697386",
    "teal": "20B7A6", "teal_dark": "137D75", "coral": "F07C65", "line": "DDD9D1",
    "white": "FFFFFF", "soft": "E6F5F2", "pale": "F0EDE6", "blue": "DCE7F6",
    "navy2": "202B40", "navy3": "29374D", "pale_red": "FFF0EB", "red_tag": "FBE0D9",
    "light": "D5DDEA", "light2": "D4DCE7", "grayblue": "C2CBDA",
}

class Slide:
    def __init__(self, bg="cream"):
        self.root = ET.Element(q(NS_P, "sld"), {"showMasterSp": "0"})
        cs = ET.SubElement(self.root, q(NS_P, "cSld"))
        bg_node = ET.SubElement(cs, q(NS_P, "bg"))
        bg_pr = ET.SubElement(bg_node, q(NS_P, "bgPr"))
        solid = ET.SubElement(bg_pr, q(NS_A, "solidFill"))
        ET.SubElement(solid, q(NS_A, "srgbClr"), {"val": COL[bg]})
        ET.SubElement(bg_pr, q(NS_A, "effectLst"))
        self.tree = ET.SubElement(cs, q(NS_P, "spTree"))
        nv = ET.SubElement(self.tree, q(NS_P, "nvGrpSpPr"))
        ET.SubElement(nv, q(NS_P, "cNvPr"), {"id": "1", "name": ""})
        ET.SubElement(nv, q(NS_P, "cNvGrpSpPr"))
        ET.SubElement(nv, q(NS_P, "nvPr"))
        grp = ET.SubElement(self.tree, q(NS_P, "grpSpPr"))
        xf = ET.SubElement(grp, q(NS_A, "xfrm"))
        ET.SubElement(xf, q(NS_A, "off"), {"x": "0", "y": "0"})
        ET.SubElement(xf, q(NS_A, "ext"), {"cx": "0", "cy": "0"})
        ET.SubElement(xf, q(NS_A, "chOff"), {"x": "0", "y": "0"})
        ET.SubElement(xf, q(NS_A, "chExt"), {"cx": "0", "cy": "0"})
        self.id = 2

    def shape(self, x, y, w, h, fill, kind="rect", line=None, end_arrow=False, flip_h=False, flip_v=False):
        sid = self.id; self.id += 1
        sp = ET.SubElement(self.tree, q(NS_P, "sp"))
        nv = ET.SubElement(sp, q(NS_P, "nvSpPr"))
        ET.SubElement(nv, q(NS_P, "cNvPr"), {"id": str(sid), "name": f"Shape {sid}"})
        ET.SubElement(nv, q(NS_P, "cNvSpPr"))
        ET.SubElement(nv, q(NS_P, "nvPr"))
        sppr = ET.SubElement(sp, q(NS_P, "spPr"))
        flip_attrs={}
        if flip_h: flip_attrs["flipH"]="1"
        if flip_v: flip_attrs["flipV"]="1"
        xf = ET.SubElement(sppr, q(NS_A, "xfrm"), flip_attrs)
        ET.SubElement(xf, q(NS_A, "off"), {"x": str(emu(x)), "y": str(emu(y))})
        ET.SubElement(xf, q(NS_A, "ext"), {"cx": str(emu(w)), "cy": str(emu(h))})
        geom = ET.SubElement(sppr, q(NS_A, "prstGeom"), {"prst": "line" if kind == "line" else "roundRect" if kind == "round" else "rect"})
        ET.SubElement(geom, q(NS_A, "avLst"))
        if fill:
            solid = ET.SubElement(sppr, q(NS_A, "solidFill")); ET.SubElement(solid, q(NS_A, "srgbClr"), {"val": COL.get(fill, fill)})
        else:
            ET.SubElement(sppr, q(NS_A, "noFill"))
        if line:
            ln = ET.SubElement(sppr, q(NS_A, "ln"), {"w": str(emu(0.025))})
            ls = ET.SubElement(ln, q(NS_A, "solidFill")); ET.SubElement(ls, q(NS_A, "srgbClr"), {"val": COL.get(line, line)})
            if end_arrow:
                ET.SubElement(ln, q(NS_A, "headEnd"), {"type": "none"})
                ET.SubElement(ln, q(NS_A, "tailEnd"), {"type": "triangle", "w": "sm", "len": "sm"})
        else:
            ET.SubElement(sppr, q(NS_A, "ln"), {"noFill": "1"})
        return sp

    def text(self, text, x, y, w, h, size=16, color="ink", bold=False, align="l", valign="t", font="Aptos"):
        # A few authoring calls use the compact legacy order (font, align, valign).
        if align == "Aptos":
            old_valign, old_font = valign, font
            align = old_valign
            valign = old_font if old_font in ("ctr", "t", "b") else "t"
            font = "Aptos"
        sp = self.shape(x, y, w, h, None)
        tx = ET.SubElement(sp, q(NS_P, "txBody"))
        body = ET.SubElement(tx, q(NS_A, "bodyPr"), {"wrap": "square", "lIns": "0", "rIns": "0", "tIns": "0", "bIns": "0", "anchor": {"t":"t", "ctr":"ctr", "b":"b"}[valign]})
        ET.SubElement(body, q(NS_A, "spAutoFit"))
        ET.SubElement(tx, q(NS_A, "lstStyle"))
        p = ET.SubElement(tx, q(NS_A, "p"))
        align_v = {"l":"l", "c":"ctr", "r":"r"}[align]
        pp = ET.SubElement(p, q(NS_A, "pPr"), {"algn": align_v})
        ET.SubElement(pp, q(NS_A, "buNone"))
        for line_idx, line in enumerate(str(text).split("\n")):
            if line_idx:
                br = ET.SubElement(p, q(NS_A, "br"))
                ET.SubElement(br, q(NS_A, "rPr"), {"lang":"en-IN", "sz":str(int(size*100))})
            run = ET.SubElement(p, q(NS_A, "r"))
            rp = ET.SubElement(run, q(NS_A, "rPr"), {"lang":"en-IN", "sz":str(int(size*100)), "b":"1" if bold else "0", "dirty":"0"})
            sf = ET.SubElement(rp, q(NS_A, "solidFill")); ET.SubElement(sf, q(NS_A, "srgbClr"), {"val": COL.get(color,color)})
            latin = ET.SubElement(rp, q(NS_A, "latin"), {"typeface":font})
            ET.SubElement(rp, q(NS_A, "ea"), {"typeface":font})
            ET.SubElement(rp, q(NS_A, "cs"), {"typeface":font})
            t = ET.SubElement(run, q(NS_A, "t")); t.text = line
        return sp

    def rect(self,x,y,w,h,color,round=True):
        return self.shape(x,y,w,h,color,"round" if round else "rect")

    def line(self,x1,y1,x2,y2,color="muted",arrow=False):
        dx=x2-x1; dy=y2-y1
        left=min(x1,x2); top=min(y1,y2)
        width=max(abs(dx),.001); height=max(abs(dy),.001)
        return self.shape(left,top,width,height,None,"line",color,arrow,dx<0,dy<0)

    def picture(self, x, y, w, h, rel_id="rId2", crop_left=0, crop_right=0):
        sid=self.id; self.id+=1
        pic=ET.SubElement(self.tree,q(NS_P,"pic"))
        nv=ET.SubElement(pic,q(NS_P,"nvPicPr"))
        ET.SubElement(nv,q(NS_P,"cNvPr"),{"id":str(sid),"name":"Generated ASF lifecycle illustration"})
        ET.SubElement(nv,q(NS_P,"cNvPicPr"))
        ET.SubElement(nv,q(NS_P,"nvPr"))
        fill=ET.SubElement(pic,q(NS_P,"blipFill"))
        ET.SubElement(fill,q(NS_A,"blip"),{q(NS_R,"embed"):rel_id})
        ET.SubElement(fill,q(NS_A,"srcRect"),{"l":str(crop_left),"r":str(crop_right)})
        stretch=ET.SubElement(fill,q(NS_A,"stretch")); ET.SubElement(stretch,q(NS_A,"fillRect"))
        sppr=ET.SubElement(pic,q(NS_P,"spPr"))
        xf=ET.SubElement(sppr,q(NS_A,"xfrm"))
        ET.SubElement(xf,q(NS_A,"off"),{"x":str(emu(x)),"y":str(emu(y))})
        ET.SubElement(xf,q(NS_A,"ext"),{"cx":str(emu(w)),"cy":str(emu(h))})
        geom=ET.SubElement(sppr,q(NS_A,"prstGeom"),{"prst":"rect"}); ET.SubElement(geom,q(NS_A,"avLst"))

    def pill(self,text,x,y,w,bg,fg="ink"):
        self.rect(x,y,w,.34,bg)
        self.text(text,x,y+.045,w,.22,9,fg,True,"c","ctr")

    def card(self,x,y,w,h,title,body,accent="teal",title_size=15,body_size=12):
        self.rect(x,y,w,h,"white")
        self.rect(x+.20,y+.19,.055,h-.38,accent,False)
        self.text(title,x+.40,y+.20,w-.60,.32,title_size,"ink",True)
        self.text(body,x+.40,y+.64,w-.63,h-.80,body_size,"muted")

def base(section,title,subtitle="",number=1):
    s=Slide()
    s.text("ASF  /  "+section.upper(),.62,.28,7.6,.22,9,"muted",True)
    s.text(title,.62,.67,12.05,.59,27,"ink",True)
    if subtitle: s.text(subtitle,.64,1.32,12,.44,13,"muted")
    s.shape(.62,7.14,12.05,.012,"line")
    s.text("AGENT SKILL FOUNDRY  ·  KSOU  ·  M.Sc. COMPUTER SCIENCE",.62,7.20,10.5,.16,8,"muted")
    s.text(f"{number:02}",12.08,7.18,.58,.18,9,"muted",True,"r")
    return s

slides=[]

# 1 Cover
s=Slide("navy")
s.text("M.Sc. Computer Science  /  Project dissertation",.78,.58,7.5,.2,9,"teal",True)
s.text("Agent Skill\nFoundry",.78,1.20,7.6,1.55,39,"white",True)
s.text("A Dynamic Skill Lifecycle Management Framework for Agentic AI Systems",.82,3.04,7.2,.90,19,"light")
s.rect(.82,4.18,.78,.055,"coral",False)
s.text("Sanath Goutham  ·  Reg. No. 08P241272300047",.82,4.52,7,.33,14,"white",True)
s.text("Karnataka State Open University, Mysore",.82,4.92,7,.28,12,"grayblue")
s.text("Guide: Dr. Naveen Kumar C. G.  ·  Associate Professor",.82,5.34,7.3,.3,12,"grayblue")
s.text("PROJECT DISSERTATION  ·  2026",.82,6.77,6.5,.19,9,"teal",True)
s.picture(8.15,1.28,5.12,4.82,crop_left=23000,crop_right=6400)
slides.append(s)

# 2 Motivation
s=base("Motivation","Useful procedures should survive the conversation","An agent may solve a task once, but a dependable system needs a safe way to keep and reuse the method.",2)
s.card(.70,2.12,3.78,2.66,"One-off success","A good procedure can disappear when a conversation ends. Similar work may need to be reconstructed again.","teal",16,13)
s.card(4.78,2.12,3.78,2.66,"Generated risk","A model can propose a capability, but the proposal may be incomplete, unsuitable, or unsafe to execute.","coral",16,13)
s.card(8.86,2.12,3.78,2.66,"Governance gap","Without review, version history, and traceability, a growing skill library is hard to trust and maintain.","teal_dark",16,13)
s.rect(.70,5.18,11.94,.92,"navy")
s.text("PROJECT QUESTION",.98,5.43,1.65,.22,9,"teal",True)
s.text("How can reusable agent skills be managed, checked, and made available for later tasks?",2.65,5.34,9.5,.47,17,"white",True)
slides.append(s)

# 3 Problem
s=base("Problem","The problem is a lifecycle problem","Skill creation, quality control, availability, and change history must work together.",3)
problems=[("01","Reconstruction","Useful task procedures are not automatically carried forward."),("02","Unverified candidates","Generated code or instructions need review and validation."),("03","Uncontrolled reuse","Only suitable, approved capabilities should reach task execution."),("04","Weak change trace","Teams need a way to inspect versions and lifecycle events over time.")]
for i,(num,title,body) in enumerate(problems):
    col=i%2; row=i//2; x=.82+col*6; y=2.12+row*1.70
    s.rect(x,y,5.62,1.38,"white"); s.text(num,x+.24,y+.24,.48,.28,14,"teal_dark",True)
    s.text(title,x+.88,y+.21,4.45,.31,16,"ink",True); s.text(body,x+.88,y+.63,4.43,.5,12,"muted")
s.text("The prototype focuses on governed skill reuse, not autonomous self-modification.",1.03,5.86,11.4,.36,15,"teal_dark",True,"Aptos","c")
slides.append(s)

# 4 Aim / objectives
s=base("Scope","Aim, objectives & project boundary","A local-first prototype that makes skill reuse reviewable and traceable.",4)
s.rect(.74,2.02,11.9,1,"navy"); s.text("AIM",1,2.25,.65,.22,10,"teal",True)
s.text("Build a prototype to create, govern, and reuse skills through a controlled lifecycle.",1.84,2.18,10.2,.43,18,"white",True)
objs=["Define a structured skill format","Support proposal, review, and revision","Require tests before Python skill approval","Restrict Runner to approved skills","Keep version and audit records"]
for i,item in enumerate(objs):
    x=.83+(i%3)*4.05; y=3.44+(i//3)*1.18
    s.rect(x,y,3.72,.86,"white"); s.rect(x+.2,y+.25,.32,.32,"soft")
    s.text(f"{i+1:02}",x+.2,y+.29,.32,.16,9,"teal_dark",True,"c","ctr")
    s.text(item,x+.68,y+.21,2.85,.47,12,"ink",True)
s.pill("IN SCOPE  ·  LOCAL PROTOTYPE",.9,5.98,3.15,"soft","teal_dark")
s.pill("OUT OF SCOPE  ·  FOUNDATION-MODEL TRAINING",4.35,5.98,4.38,"pale","muted")
s.pill("NO UNRESTRICTED AUTONOMOUS LEARNING",9.05,5.98,3.32,"pale","muted")
slides.append(s)

# 5 Methodology
s=base("Methodology","Iterative development from roles to evidence","Short implementation cycles translated the proposed lifecycle into working application flows.",5)
steps=[("01","Specify","Roles, lifecycle,\ncontrols"),("02","Build","Web workspaces\nand persistence"),("03","Integrate","Review, approval,\nexecution, audit"),("04","Verify","Automated checks\nand scenarios")]
for i,(num,title,body) in enumerate(steps):
    x=.83+i*3.12; s.rect(x,2.55,2.62,2.14,"white"); s.rect(x+.2,2.78,.55,.38,"soft")
    s.text(num,x+.2,2.86,.55,.19,10,"teal_dark",True,"c","ctr"); s.text(title,x+.21,3.34,2.2,.33,16,"ink",True)
    s.text(body,x+.21,3.81,2.2,.62,12,"muted")
    if i<3: s.line(x+2.66,3.63,x+3.02,3.63,"teal",True)
s.rect(.84,5.19,11.72,.9,"pale"); s.text("Evaluation design",1.08,5.43,1.65,.24,12,"ink",True)
s.text("A controlled baseline-versus-ASF comparison was planned; results are not yet available.",2.93,5.38,9.2,.32,14,"muted")
slides.append(s)

# 6 Architecture
s=base("Architecture","One library, two carefully bounded workspaces","Separate agent roles share governed capabilities and application services.",6)
s.rect(.88,2.1,3.52,1.35,"white"); s.pill("PROPOSE",1.14,2.3,.94,"soft","teal_dark")
s.text("Skill Foundry",1.15,2.76,2.8,.33,17,"ink",True); s.text("Create · review · test · approve",1.15,3.13,2.95,.18,10,"muted")
s.rect(8.92,2.1,3.52,1.35,"white"); s.pill("EXECUTE",9.18,2.3,.94,"blue","teal_dark")
s.text("Skill Runner",9.19,2.76,2.8,.33,17,"ink",True); s.text("Task · retrieve · execute approved",9.19,3.13,3.05,.18,10,"muted")
s.rect(4.96,2.1,3.36,1.35,"navy"); s.text("APPROVED SKILL\nLIBRARY",5.27,2.44,2.74,.63,18,"white",True,"Aptos","c","ctr")
s.line(4.42,2.77,4.89,2.77,"teal",True); s.line(8.38,2.77,8.87,2.77,"teal",True)
s.rect(1.41,4.31,10.51,1.22,"pale"); s.text("SHARED APPLICATION SERVICES",1.72,4.55,2.85,.24,10,"teal_dark",True)
for text,x,w in (("FastAPI web app",4.9,1.55),("SQLite records",6.57,1.50),("LLM provider",8.19,1.40),("Docker / local",9.71,1.60)):
    s.pill(text,x,4.52,w,"white","ink")
s.text("Conversations are role-specific and volatile; the approved library and lifecycle records persist.",1.16,5.97,11,.34,13,"muted",False,"Aptos","c")
slides.append(s)

# 7 Lifecycle
s=base("Lifecycle","A controlled path from idea to reuse","Runner access begins only after an explicit approval step.",7)
labels=[("DRAFT","Candidate created"),("REVIEW","Inspect & edit"),("TEST","Validate behavior"),("APPROVE","Human decision"),("ACTIVE","Runner eligible")]
for i,(title,body) in enumerate(labels):
    x=.73+i*2.53; c="coral" if i==3 else "teal"
    s.rect(x,2.44,2.10,1.38,"pale_red" if i==3 else "white"); s.rect(x+.18,2.66,.43,.40,c)
    s.text(f"{i+1:02}",x+.18,2.77,.43,.17,9,"white",True,"c","ctr")
    s.text(title,x+.18,3.18,1.76,.23,12,"ink",True); s.text(body,x+.18,3.52,1.8,.24,10,"muted")
    if i<4: s.line(x+2.12,3.13,x+2.43,3.13,"muted",True)
s.rect(1.45,4.59,4.75,.83,"soft"); s.text("NEEDS REVISION",1.73,4.85,1.65,.20,11,"teal_dark",True)
s.text("Feedback returns a candidate to edit and retest.",3.34,4.81,2.58,.27,11,"muted"); s.line(3,3.89,3,4.54,"teal_dark",True)
s.rect(7.08,4.59,4.77,.83,"pale"); s.text("UPDATE / DEPRECATE",7.35,4.85,2.05,.20,11,"ink",True)
s.text("New versions preserve lineage; deprecated skills leave normal Runner use.",9.35,4.73,2.25,.52,10,"muted"); s.line(10.92,3.89,10.92,4.54,"coral",True)
s.text("Python and hybrid skills require a passing test for the current source before approval.",1.24,5.94,10.9,.34,13,"teal_dark",True,"Aptos","c")
slides.append(s)

# 8 Workspace roles
s=base("Workspaces","Foundry governs. Runner gets things done.","Different responsibilities are reflected in separate pages, prompts, tools, and conversation histories.",8)
s.rect(.88,2.08,5.56,3.55,"white"); s.rect(.88,2.08,5.56,.13,"teal",False)
s.text("SKILL FOUNDRY",1.2,2.43,3.7,.34,20,"ink",True); s.pill("GOVERNANCE ROLE",4.66,2.42,1.48,"soft","teal_dark")
for i,item in enumerate(["Proposes a complete skill candidate","Lets reviewer inspect and edit fields","Runs tests for executable candidates","Approves new skills and revisions","Deprecates skills and records events"]):
    s.text("•",1.23,3.1+i*.43,.18,.24,14,"teal_dark",True); s.text(item,1.56,3.1+i*.43,4.48,.29,12,"muted")
s.rect(6.86,2.08,5.56,3.55,"white"); s.rect(6.86,2.08,5.56,.13,"coral",False)
s.text("SKILL RUNNER",7.18,2.43,3.7,.34,20,"ink",True); s.pill("TASK ROLE",10.79,2.42,1.25,"blue","teal_dark")
for i,item in enumerate(["Accepts ordinary user tasks","Checks the approved library first","Selects an available skill when relevant","Executes the approved capability","Records execution outcomes"]):
    s.text("•",7.21,3.1+i*.43,.18,.24,14,"coral",True); s.text(item,7.54,3.1+i*.43,4.48,.29,12,"muted")
s.text("Shared library and configuration  ·  distinct tools and role boundaries  ·  volatile, separate chats",1.16,6.04,11.15,.3,12,"teal_dark",True,"Aptos","c")
slides.append(s)

# 9 Proposal flow
s=base("Implementation","From candidate proposal to approved version","A person remains in the promotion loop, and validation is tied to the exact source.",9)
flow=[("1","Propose","Structured instructions, inputs, tests, and optional Python source"),("2","Review","Edit content; inspect permissions and expected behavior"),("3","Test","Run candidate tests; inspect result and failures"),("4","Approve","Promote explicitly; write skill and version records")]
for i,(num,title,body) in enumerate(flow):
    x=.83+i*3.11; s.rect(x,2.4,2.65,2.06,"white"); s.rect(x+.2,2.62,.42,.42,"coral" if i==3 else "teal")
    s.text(num,x+.2,2.73,.42,.18,10,"white",True,"c","ctr"); s.text(title,x+.2,3.21,2.1,.32,16,"ink",True)
    s.text(body,x+.2,3.66,2.17,.55,11,"muted")
    if i<3: s.line(x+2.69,3.4,x+3.03,3.4,"teal",True)
s.rect(1,5.05,11.34,.93,"pale"); s.text("GUARDRAIL",1.29,5.36,1.08,.2,10,"coral",True)
s.text("Changing Python source invalidates the previous pass: retest before a new approval.",2.58,5.26,9.3,.38,14,"ink",True)
slides.append(s)

# 10 Persistence
s=base("Data","What persists—and what resets","SQLite and the approved skill folder hold lifecycle state; draft work stays in process memory.",10)
s.rect(.88,2.13,5.66,3.48,"white"); s.pill("PERSISTED",1.18,2.42,1.25,"soft","teal_dark")
s.text("SQLite + approved skill folders",1.18,2.97,4.8,.36,17,"ink",True)
for i,item in enumerate(["Current approved skills","Version snapshots and lineage","Governance and audit events","Execution attempts and outcomes","SKILL.md and optional skill.py files"]):
    s.text("✓",1.20,3.52+i*.36,.2,.22,12,"teal_dark",True); s.text(item,1.52,3.5+i*.36,4.55,.27,11,"muted")
s.rect(6.82,2.13,5.6,3.48,"navy"); s.pill("IN MEMORY",7.13,2.42,1.35,"navy3","teal")
s.text("Current session state",7.13,2.97,4.7,.36,17,"white",True)
for i,item in enumerate(["Draft candidates","Foundry conversation history","Runner conversation history"]):
    s.text(item,7.18,3.6+i*.4,3.9,.25,13,"light")
s.rect(7.14,4.91,4.84,.4,"navy3"); s.text("Application restart clears in-memory work.",7.28,5.01,4.56,.19,10,"coral",True)
slides.append(s)

# 11 Runner usage
s=base("Execution","How Runner uses an approved capability","Current retrieval is local lexical matching over skill metadata and instructions.",11)
runsteps=[("01","User task","Natural-language request"),("02","Lookup","Approved skills only"),("03","Select","Relevant capability"),("04","Execute","Record the outcome")]
for i,(num,title,body) in enumerate(runsteps):
    x=.91+i*3.05; s.rect(x,2.55,2.36,1.62,"white")
    s.text(num,x+.2,2.78,.5,.26,13,"teal_dark",True); s.text(title,x+.2,3.18,1.95,.3,15,"ink",True)
    s.text(body,x+.2,3.58,1.94,.39,10,"muted")
    if i<3: s.line(x+2.42,3.33,x+2.94,3.33,"teal",True)
s.rect(.93,4.8,11.54,.84,"blue"); s.text("RETRIEVAL LIMIT",1.2,5.1,1.58,.2,10,"teal_dark",True)
s.text("Token overlap + lightweight synonym/fuzzy matching + field weights; no embeddings or vector store.",2.94,5.01,9.12,.37,13,"ink",True)
s.text("Examples present in the demo library include calculator, JSON validation, weather lookup, and API calling.",1.2,5.94,10.94,.32,12,"muted",False,"Aptos","c")
slides.append(s)

# 12 Execution controls
s=base("Execution","Python skill execution is bounded, with a clear trust boundary","Runtime behavior depends on the configured backend.",12)
s.rect(.9,2.12,5.35,3.37,"white"); s.pill("DEFAULT  ·  DOCKER",1.22,2.43,2.05,"soft","teal_dark")
s.text("Child-process runner",1.23,3.01,4.5,.34,18,"ink",True)
s.text("• Constrained container\n• Resource and filesystem restrictions\n• 15-second execution timeout\n• Output and result are captured",1.26,3.61,4.52,1.3,13,"muted")
s.rect(6.7,2.12,5.35,3.37,"pale_red"); s.pill("OPTIONAL  ·  LOCAL MODE",7.02,2.43,2.27,"red_tag","coral")
s.text("Same process boundary, less isolation",7.03,3.01,4.5,.56,16,"ink",True)
s.text("• Runs with current Windows-user permissions\n• Can access files, programs, and network\n• Not a security sandbox\n• Use only with trusted code",7.06,3.74,4.52,1.22,12,"muted")
s.text("A child process and timeout improve control, but they do not make arbitrary code safe.",1.2,5.94,10.94,.34,13,"coral",True,"Aptos","c")
slides.append(s)

# 13 Verification
s=base("Verification","Verification covers the important lifecycle paths","Project tests exercise expected behaviors; this slide describes coverage, not a fresh test run.",13)
tests=[("Lifecycle","Draft, edit, request changes, reject, and approve"),("Approval guardrail","Reject Python approval without a current passing test"),("Role boundaries","Keep Foundry proposal tools separate from Runner tools"),("Execution","Check values, errors, timeouts, and execution records"),("Observability","Inspect request IDs, logs, and dashboard summaries")]
for i,(title,body) in enumerate(tests):
    y=2.11+i*.72; s.rect(.96,y,11.46,.57,"white"); s.rect(1.14,y+.15,.24,.24,"soft")
    s.text("✓",1.14,y+.18,.24,.17,9,"teal_dark",True,"c","ctr")
    s.text(title,1.62,y+.14,2.47,.25,12,"ink",True); s.text(body,4.25,y+.14,7.75,.25,11,"muted")
s.text("The repository documents a prior offline run; it was not rerun or independently verified for this presentation.",1.14,6.02,11,.3,11,"muted",False,"Aptos","c")
slides.append(s)

# 14 Observability
s=base("Observability","A request can be traced across the application","Operational signals support debugging and make governance events visible.",14)
s.rect(.9,2.14,4.07,3.65,"navy"); s.text("REQUEST",1.23,2.49,2.8,.28,11,"teal",True)
s.text("Request ID",1.23,3.06,2.75,.28,17,"white",True)
s.text("HTTP call → agent run → model/tool events → outcome",1.23,3.52,3.2,.82,12,"light")
s.pill("LOG CORRELATION",1.23,4.88,1.83,"navy3","teal")
s.card(5.35,2.14,3.24,1.54,"Lifecycle audit","Approvals, revisions, deprecations, and execution attempts.","teal",14,11)
s.card(8.93,2.14,3.24,1.54,"Agent activity","Runs, model calls, tool activity, and reported outcomes.","coral",14,11)
s.card(5.35,4,3.24,1.54,"Request health","Failures, duration, request volume, and correlation IDs.","teal_dark",14,11)
s.card(8.93,4,3.24,1.54,"Usage summary","Tool counts and provider-reported tokens when available.","teal",14,11)
s.text("Tokens depend on what the configured model endpoint reports; missing values remain unavailable.",1.08,6.15,11.3,.28,11,"muted",False,"Aptos","c")
slides.append(s)

# 15 Findings and limitations
s=base("Findings","A working governance prototype—with evaluation still ahead","The deliverable demonstrates controlled skill lifecycle flows; comparative effectiveness is an open question.",15)
s.rect(.91,2.1,5.55,3.68,"white"); s.pill("IMPLEMENTED",1.23,2.4,1.48,"soft","teal_dark")
s.text("Capabilities in the prototype",1.24,2.97,4.65,.34,17,"ink",True)
for i,item in enumerate(["Separate Foundry and Runner workspaces","Review, edit, test, and explicit approval","Version snapshots and lifecycle audit trail","Approved-skill lookup and execution","Execution and operational logging"]):
    s.text("✓",1.25,3.51+i*.37,.22,.22,12,"teal_dark",True); s.text(item,1.58,3.5+i*.37,4.48,.24,11,"muted")
s.rect(6.83,2.1,5.55,3.68,"navy"); s.pill("NOT YET MEASURED",7.15,2.4,1.91,"navy3","coral")
s.text("Claims requiring an evaluation",7.16,2.97,4.65,.34,17,"white",True)
for i,item in enumerate(["Baseline vs ASF task success","Retrieval relevance and latency","Reuse rate across a controlled task set","Skill-version regression outcomes","No semantic embeddings/vector store today"]):
    s.text("·",7.17,3.51+i*.37,.22,.22,14,"coral",True); s.text(item,7.5,3.5+i*.37,4.48,.24,11,"light2")
s.text("No performance improvement or semantic-retrieval claim is made.",1.16,6.08,11,.32,14,"teal_dark",True,"Aptos","c")
slides.append(s)

# 16 Conclusion
s=base("Conclusion","A foundation for safer, reusable agent capabilities","The contribution is a practical lifecycle prototype that separates capability governance from task execution.",16)
s.rect(.92,2.11,11.5,1.13,"navy")
s.text("CREATE  →  VALIDATE  →  APPROVE  →  REUSE  →  TRACE",1.23,2.5,10.8,.34,20,"white",True,"Aptos","c")
s.card(.94,3.72,3.52,1.58,"Immediate next step","Run the fixed-task baseline comparison and record the protocol and outcomes.","coral",14,11)
s.card(4.89,3.72,3.52,1.58,"Retrieval improvement","Evaluate stronger ranking or semantic retrieval against the current lexical baseline.","teal",14,11)
s.card(8.84,3.72,3.52,1.58,"Governance growth","Explore policy controls, duplicate detection, skill composition, and regression checks.","teal_dark",14,11)
s.text("Current system: local-first prototype  ·  Next research step: measure behavior on a defined task set",1.1,5.93,11.35,.32,12,"muted",False,"Aptos","c")
slides.append(s)

# 17 Closing
s=Slide("navy"); s.rect(0,6.96,13.333,.54,"teal",False)
s.text("Agent Skill Foundry  /  Project dissertation",.88,.67,5.7,.2,9,"teal",True)
s.text("Thank you",.88,1.55,7.4,.88,42,"white",True)
s.text("Questions and discussion",.92,2.62,6.5,.48,22,"light")
s.rect(.92,3.52,.77,.055,"coral",False)
s.text("Sanath Goutham  ·  M.Sc. Computer Science",.92,4,7.4,.34,15,"white",True)
s.text("Karnataka State Open University, Mysore",.92,4.48,7.4,.28,12,"grayblue")
s.text("Guide: Dr. Naveen Kumar C. G.",.92,4.9,7.4,.28,12,"grayblue")
s.text("17",12.08,6.57,.5,.25,10,"white",True,"r")
slides.append(s)

def make_slide_xml(slide):
    clr = ET.SubElement(slide.root, q(NS_P, "clrMapOvr")); ET.SubElement(clr, q(NS_A, "masterClrMapping"))
    return ET.tostring(slide.root, encoding="utf-8", xml_declaration=True)

def make_rels(include_image=False):
    root = ET.Element(q(NS_REL,"Relationships"))
    ET.SubElement(root,q(NS_REL,"Relationship"),{"Id":"rId1","Type":"http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout","Target":"../slideLayouts/slideLayout1.xml"})
    if include_image:
        ET.SubElement(root,q(NS_REL,"Relationship"),{"Id":"rId2","Type":"http://schemas.openxmlformats.org/officeDocument/2006/relationships/image","Target":"../media/asf_lifecycle_illustration.png"})
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)

def update_presentation(data):
    root=ET.fromstring(data)
    sld_ids=root.find(f"{q(NS_P,'sldIdLst')}")
    rel_path="ppt/_rels/presentation.xml.rels"
    relroot=ET.fromstring(ARCHIVE.read(rel_path))
    rels={el.attrib["Id"]:el.attrib["Target"] for el in relroot}
    # Keep presentation's first 17 slide relationship IDs, mapping to rebuilt slide parts.
    ids=list(sld_ids)[:17]
    while len(sld_ids): sld_ids.remove(sld_ids[0])
    for idx,sid in enumerate(ids,1):
        sid.set(q(NS_R,"id"),f"rId{idx+1}"); sld_ids.append(sid)
    newrels=ET.Element(q(NS_REL,"Relationships"))
    for rel in relroot:
        target=rel.attrib.get("Target","")
        if target.startswith("slides/slide"):
            continue
        newrels.append(rel)
    for idx in range(1,18):
        ET.SubElement(newrels,q(NS_REL,"Relationship"),{"Id":f"rId{idx+1}","Type":"http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide","Target":f"slides/slide{idx}.xml"})
    return ET.tostring(root,encoding="utf-8",xml_declaration=True),ET.tostring(newrels,encoding="utf-8",xml_declaration=True)

with zipfile.ZipFile(SOURCE,"r") as src:
    ARCHIVE=src
    presentation_xml,presentation_rels=update_presentation(src.read("ppt/presentation.xml"))
    with zipfile.ZipFile(OUTPUT,"w",zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            name=item.filename
            if re.fullmatch(r"ppt/slides/slide\d+\.xml",name) or re.fullmatch(r"ppt/slides/_rels/slide\d+\.xml\.rels",name):
                continue
            if name=="ppt/presentation.xml":
                content=presentation_xml
            elif name=="ppt/_rels/presentation.xml.rels":
                content=presentation_rels
            elif name=="[Content_Types].xml":
                ct=ET.fromstring(src.read(name))
                for el in list(ct):
                    part=el.attrib.get("PartName","")
                    if re.fullmatch(r"/ppt/slides/slide\d+\.xml",part): ct.remove(el)
                for idx in range(1,18):
                    ET.SubElement(ct,"{http://schemas.openxmlformats.org/package/2006/content-types}Override",{"PartName":f"/ppt/slides/slide{idx}.xml","ContentType":"application/vnd.openxmlformats-officedocument.presentationml.slide+xml"})
                content=ET.tostring(ct,encoding="utf-8",xml_declaration=True)
            else:
                content=src.read(name)
            dst.writestr(item,content)
        for idx,slide in enumerate(slides,1):
            dst.writestr(f"ppt/slides/slide{idx}.xml",make_slide_xml(slide))
            dst.writestr(f"ppt/slides/_rels/slide{idx}.xml.rels",make_rels(idx==1))
        dst.write(HERO,"ppt/media/asf_lifecycle_illustration.png")
print(f"Created {OUTPUT} with {len(slides)} slides")



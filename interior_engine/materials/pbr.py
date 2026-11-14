"""Interior's deterministic, external-texture-free physically-scaled Blender materials (v1)."""
import bpy, math

def rgba(hexval):
    h=hexval.lstrip("#")
    s=[int(h[i:i+2],16)/255.0 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in s)+(1.0,)

def node(nodes,typ,x=0,y=0):
    n=nodes.new(typ); n.location=(x,y); return n

# task08: (noise scale per metre, dark, light, bump distance m) for the festive materials
FESTIVE_TEX={
    "frosting_cream":(160,"#E6D8BF","#F8EEDC",.0004),"frosting_blush":(160,"#DDB2A3","#F1D0C4",.0004),
    "frosting_cocoa":(160,"#5E3B2C","#82563F",.0004),"frosting_sage":(160,"#AAB597","#C8D1B8",.0004),
    "cake_sponge":(900,"#C99F68","#E6C28E",.0005),"berry_red":(700,"#7A1D2B","#A3303F",.0001),
    "wax_ivory":(500,"#E6DDCB","#F6EFE2",.00006),"wax_blush":(500,"#CA8F80","#DFAB99",.00006),
    "wax_sage":(500,"#9DA98B","#B5BFA3",.00006),"wax_charcoal":(500,"#46443F","#5A5852",.00006),
    "wick_black":(900,"#1E1B18","#34302B",.0001),
    "gift_kraft":(1400,"#AA8156","#C69E71",.00012),"gift_cream":(1400,"#E3DACA","#F5EEE2",.0001),
    "gift_sage":(1400,"#84917A","#9AA78E",.0001),"gift_ink":(1400,"#37414D","#4A5562",.0001),
    "gift_clay":(1400,"#A6614A","#C17A5F",.0001),
    "ribbon_ivory":(2400,"#E6DFD0","#F8F3EA",.00004),"ribbon_rust":(2400,"#8A4128","#A95436",.00004),
    "ribbon_sage":(2400,"#738266","#8B9A7F",.00004),"ribbon_gold":(2400,"#A9844A","#C8A266",.00004),
    "cable_dark":(600,"#252422","#36342F",.00003),
    "petal_cream":(1100,"#E6DBC6","#F8F0E2",.0001),"petal_coral":(1100,"#D07C61","#E99B80",.0001),
    "petal_peony":(1100,"#CC8C99","#E5AAB4",.0001),
    # task09: latex balloons (very fine, low bump) and a blush cotton for bunting
    "balloon_blush":(300,"#D9A99A","#E6BBAE",.00002),"balloon_sage":(300,"#909C84","#A2AD95",.00002),
    "balloon_cream":(300,"#EAE0CD","#F6EEDF",.00002),"balloon_clay":(300,"#B4694C","#C47A5C",.00002),
    "balloon_gold":(300,"#B08C55","#C7A46B",.00002),
    "fabric_blush":(900,"#CFA394","#E0B7A9",.00025),
    # task10: silvered mirror glass (near-perfect specular) and curtain sheer
    "mirror":(60,"#C9CFD0","#D3D8D9",.0),"linen_sheer":(1800,"#E6DDCD","#F4EDE1",.00008),
    # 2026-11-11 P2: raw stoneware foot ring under glazed pieces (gritty, matte)
    "ceramic_bisque":(1300,"#B9A68C","#D8C8B0",.00030),
    "ceramic_white":(950,"#E5E3DE","#FAF9F6",.00008),
    "leather_black":(390,"#161A1F","#33383D",.00012),
    "leather_brown":(390,"#674837","#A77C59",.00012),
    "cotton":(1650,"#DCD3C5","#F5EFE6",.00015),
    "velvet":(2200,"#4C5E66","#778790",.00006),
}

def create(name):
    cached=bpy.data.materials.get("Interior/"+name)
    if cached: return cached
    palette={
      "oak":("#C99B68",.45,0),"walnut":("#77503B",.42,0),
      "linen":("#D8C8B0",.80,0),"sofa_fabric":("#89947B",.78,0),
      "ceramic":("#E7DED0",.38,0),"glass":("#FFFFFF",.035,0),
      "ceramic_white":("#F5F4F0",.35,0),"leather_black":("#22262B",.58,0),"leather_brown":("#825D42",.58,0),"cotton":("#E8E0D2",.84,0),"velvet":("#637782",.62,0),
      "glass_clear":("#FFFFFF",.035,0),
      "brass":("#B18A51",.30,1),"wall_paint":("#F3EDE2",.88,0),
      "dark_wood":("#4B4A43",.46,0),"linen_oat":("#D8C8B0",.82,0),
      "fabric_clay":("#B86F50",.77,0),
      "cotton_white":("#F1ECE3",.84,0),
      "metal_dark":("#4B4A43",.42,1),"ceramic_sage":("#8E9A82",.42,0),
      "glass_opal":("#F4F1EA",.22,0),"bulb_opal":("#FBF3E4",.30,0),
      "lacquer_cream":("#ECE4D5",.48,0),"lacquer_sage":("#8E9A84",.50,0),
      "travertine":("#D9CBB2",.58,0),
      "wool_rug":("#DDD0BA",.92,0),"wool_rug_clay":("#B57A5C",.92,0),
      "wool_rug_sage":("#9AA38C",.92,0),"wool_rug_charcoal":("#5A5853",.92,0),
      "jute_rug":("#B89D74",.90,0),
      "terracotta":("#B8724F",.82,0),"soil":("#4A3B2E",.95,0),
      "leaf_green":("#56693F",.48,0),"leaf_dark":("#3D4F32",.45,0),"leaf_sage":("#87987F",.55,0),
      "leaf_olive":("#6E7444",.50,0),"stem_green":("#6B7748",.60,0),"petal_blush":("#E2BFAE",.62,0),
      "ceramic_charcoal":("#55534E",.40,0),"book_paper":("#EDE4D1",.86,0),
      "book_cloth_sage":("#8C987F",.80,0),"book_cloth_clay":("#B0705A",.78,0),
      "book_cloth_oat":("#D6C7AA",.80,0),"book_cloth_charcoal":("#4E4C48",.76,0),
      "book_cloth_ink":("#4A5560",.74,0),"book_cloth_ochre":("#BE9550",.78,0),
      "book_cloth_cream":("#EDE6D6",.80,0),
      "fabric_ochre":("#C08A3E",0.8,0),"fabric_ink":("#4D5866",0.78,0),"velvet_rust":("#9C5A3C",0.62,0),"wool_knit_oat":("#D9CDB8",0.93,0),"wool_knit_charcoal":("#5B5954",0.93,0),"stainless":("#C9C8C4",0.22,1),
      "water":("#FFFFFF",.02,0),"water_clear":("#FFFFFF",.008,0),
      "glass_ceramic_black":("#141316",.16,0),"display_gloss_black":("#0C1015",.12,0),
      "felt_sage":("#64705A",.91,0),
      "insect_screen":("#272728",.86,0),"bulb_string_lit":("#FFF1D6",.25,0),
      # task08 festive set (noise look comes from FESTIVE_TEX below)
      "frosting_cream":("#F1E6D2",.55,0),"frosting_blush":("#E8C3B5",.55,0),"frosting_cocoa":("#6E4836",.50,0),
      "frosting_sage":("#B9C3A8",.55,0),"cake_sponge":("#D8B27C",.85,0),"berry_red":("#8E2433",.30,0),
      "wax_ivory":("#F0E8D8",.45,0),"wax_blush":("#E2B9AA",.45,0),"wax_sage":("#A9B497",.45,0),"wax_charcoal":("#4F4D49",.45,0),
      "wick_black":("#26231F",.90,0),
      "gift_kraft":("#B98F62",.80,0),"gift_cream":("#EEE6D6",.70,0),"gift_sage":("#8F9C83",.70,0),
      "gift_ink":("#3F4A57",.70,0),"gift_clay":("#B46C50",.72,0),
      "ribbon_ivory":("#F2ECDF",.35,0),"ribbon_rust":("#9A4A2E",.35,0),"ribbon_sage":("#7F8E73",.35,0),"ribbon_gold":("#B99256",.30,0),
      "cable_dark":("#2C2B29",.50,0),
      "petal_cream":("#F1E8D6",.60,0),"petal_coral":("#DE8A6E",.60,0),"petal_peony":("#D99AA6",.60,0),
      "flame":("#FFB347",.50,0),"bulb_string":("#FFF1D6",.25,0),
      # task09
      "balloon_blush":("#DFB2A4",.30,0),"balloon_sage":("#97A38B",.32,0),"balloon_cream":("#F0E7D6",.30,0),
      "balloon_clay":("#BC7254",.32,0),"balloon_gold":("#BC9760",.34,1),"fabric_blush":("#D8AD9F",.80,0),
      # task10
      "mirror":("#D0D5D6",.02,1),"linen_sheer":("#EEE6D8",.86,0),
      "ceramic_bisque":("#CDBBA2",.88,0),
      # 2026-11-12 task23 P1: finishes declared by night-sprint enums (bookend, boot tray, clock,
      # chest, bedside table, console, carafe, plant pot) that were missing here and raised
      # "Unknown material". Real finishes, not aliases: no requested name is silently replaced.
      "rubber_black":("#24272A",.91,0),"vinyl_charcoal":("#373A3E",.69,0),
      "woven_binding_ink":("#353F4C",.89,0),
      "metal_light":("#BDBCB6",.30,1),"stone_light":("#D5CBBB",.62,0),
      "marble_white":("#ECE8E0",.20,0),"concrete":("#A7A49D",.86,0)
    }
    if name not in palette: raise ValueError("Unknown material: "+name)
    color,rough,metal=palette[name]
    m=bpy.data.materials.new("Interior/"+name);m.use_nodes=True
    m.diffuse_color=rgba(color);m.roughness=rough; m.metallic=metal
    ns=m.node_tree.nodes;ns.clear();lk=m.node_tree.links
    out=node(ns,"ShaderNodeOutputMaterial",800,0)
    p=node(ns,"ShaderNodeBsdfPrincipled",550,0)
    p.inputs["Base Color"].default_value=rgba(color)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    if name in ("glass","glass_clear"):
        # EEVEE 5.2: opaque-alpha refractive surface needs DITHERED and raytrace
        # refraction; BLENDED+alpha=.18 is only a translucent overlay (round1 fog).
        p.inputs["Transmission Weight"].default_value=1.0
        p.inputs["IOR"].default_value=1.49
        p.inputs["Roughness"].default_value=.012
        p.inputs["Specular IOR Level"].default_value=.30  # less opaque-looking glare
        p.inputs["Alpha"].default_value=1.0
        m.surface_render_method="DITHERED"
        m.use_raytrace_refraction=True
        m.refraction_depth=.004
    lk.new(p.outputs["BSDF"],out.inputs["Surface"])
    if name in ("glass","glass_clear"):
        m.diffuse_color=(.93,.95,.95,.22)  # Workbench preview: see-through glass
        return m
    if name in ("glass_ceramic_black", "display_gloss_black"):
        p.inputs["IOR"].default_value = 1.50
        p.inputs["Coat Weight"].default_value = .25
        p.inputs["Coat Roughness"].default_value = rough
        return m
    if name == "insect_screen":
        # Subpixel coverage of intersecting strands without an aliasing grid.
        p.inputs["Alpha"].default_value = .24
        m.surface_render_method = "BLENDED"
        m.diffuse_color = rgba(color)[:3] + (.24,)
        return m
    if name == "water_clear":
        p.inputs["Transmission Weight"].default_value = 1.0
        p.inputs["IOR"].default_value = 1.333
        m.surface_render_method = "DITHERED"
        m.use_raytrace_refraction = True
        m.diffuse_color = (.80, .88, .92, .30)
        return m
    if name=="water":
        # Still water in a glass: clear, IOR 1.33, faint blue in the Workbench preview.
        p.inputs["Transmission Weight"].default_value=1.0
        p.inputs["IOR"].default_value=1.333
        p.inputs["Roughness"].default_value=.0
        p.inputs["Alpha"].default_value=.20
        m.surface_render_method='BLENDED'
        m.diffuse_color=(.80,.88,.92,.30)
        return m
    if name=="glass_opal":
        # Milky (opal) glass: partly transmissive, diffusing.
        p.inputs["Transmission Weight"].default_value=.45
        p.inputs["IOR"].default_value=1.48
        p.inputs["Subsurface Weight"].default_value=.25
        m.surface_render_method='BLENDED';m.diffuse_color=rgba(color)[:3]+(.82,)
        return m
    if name=="bulb_opal":
        # Lamp emitter: 2700 K warm white (Blackbody). Strength 0 by default (lamp off);
        # evening / night presets raise "Emission Strength" on Interior/bulb_opal.
        bb=node(ns,"ShaderNodeBlackbody",300,-300);bb.inputs["Temperature"].default_value=2700
        lk.new(bb.outputs["Color"],p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value=0.0
        return m
    if name=="flame":
        # Candle flame emitter: 1900 K Blackbody, always lit (a candle item without lit flame
        # simply has no flame child). Workbench preview: warm yellow-orange.
        bb=node(ns,"ShaderNodeBlackbody",300,-300);bb.inputs["Temperature"].default_value=1900
        lk.new(bb.outputs["Color"],p.inputs["Emission Color"]);lk.new(bb.outputs["Color"],p.inputs["Base Color"])
        p.inputs["Emission Strength"].default_value=6.0
        p.inputs["Transmission Weight"].default_value=.3
        m.diffuse_color=(1.0,.62,.18,1.0)
        return m
    if name in ("bulb_string", "bulb_string_lit"):
        # String-light bulb: 2200 K warm white glass; strength 0 = off (like bulb_opal), evening
        # / night presets raise "Emission Strength" on Interior/bulb_string.
        bb=node(ns,"ShaderNodeBlackbody",300,-300);bb.inputs["Temperature"].default_value=2200
        lk.new(bb.outputs["Color"],p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value=2.2 if name == "bulb_string_lit" else 0.0
        p.inputs["Transmission Weight"].default_value=.5
        m.diffuse_color=(1.0,.93,.78,1.0)
        return m
    geo=node(ns,"ShaderNodeNewGeometry",-950,0)
    texcoord=geo.outputs["Position"] # world metres, procedural scale represents physical pitch
    vector=texcoord
    if name=="mirror":
        # True reflective silver; the fixed lab supplies ray-traced foreground objects.
        p.inputs["Metallic"].default_value=1.0
        p.inputs["Roughness"].default_value=.008
        p.inputs["Base Color"].default_value=rgba("#EEF1F2")
        m.diffuse_color=(.78,.82,.84,1.0)  # Workbench fallback, not actual EEVEE reflection
        return m
    if name == "felt_sage":
        # Felt is an irregular mat of fibres rather than a repeated weave.
        p.inputs["Sheen Weight"].default_value = .26
        p.inputs["Sheen Tint"].default_value = rgba("#B2B9A0")
        p.inputs["Sheen Roughness"].default_value = .83
        fibres = node(ns, "ShaderNodeTexNoise", -500, 50)
        fibres.inputs["Scale"].default_value = 1120
        fibres.inputs["Detail"].default_value = 2
        lk.new(vector, fibres.inputs["Vector"])
        tones = node(ns, "ShaderNodeValToRGB", -240, 130)
        tones.color_ramp.elements[0].color = rgba("#56624F")
        tones.color_ramp.elements[1].color = rgba("#78846B")
        lk.new(fibres.outputs["Fac"], tones.inputs["Fac"])
        lk.new(tones.outputs["Color"], p.inputs["Base Color"])
        bump = node(ns, "ShaderNodeBump", 270, -150)
        bump.inputs["Strength"].default_value = .33
        bump.inputs["Distance"].default_value = .00022
        lk.new(fibres.outputs["Fac"], bump.inputs["Height"])
        lk.new(bump.outputs["Normal"], p.inputs["Normal"])
        return m
    if name == "velvet_rust":
        p.inputs["Sheen Weight"].default_value = .48
        p.inputs["Sheen Tint"].default_value = rgba("#F3B69B")
        p.inputs["Sheen Roughness"].default_value = .38
    if name in ("stainless", "metal_dark"):
        # Uniform alloy colour with fine directional relief, instead of broad colour speckle.
        brush = node(ns, "ShaderNodeVectorMath", -720, 0)
        brush.operation = "MULTIPLY"
        brush.inputs[1].default_value = (.055, 1, .2)
        lk.new(vector, brush.inputs[0])
        grain = node(ns, "ShaderNodeTexNoise", -460, 0)
        grain.inputs["Scale"].default_value = 820
        grain.inputs["Detail"].default_value = 1
        lk.new(brush.outputs["Vector"], grain.inputs["Vector"])
        bump = node(ns, "ShaderNodeBump", 240, -150)
        bump.inputs["Strength"].default_value = .08
        bump.inputs["Distance"].default_value = .000012
        lk.new(grain.outputs["Fac"], bump.inputs["Height"])
        lk.new(bump.outputs["Normal"], p.inputs["Normal"])
        return m
    if name in ("oak","walnut","dark_wood"):
        # Elongated non-periodic procedural wood cells. No wave oscillator:
        # a Wave node at constant frequency made the zebra stripes.
        woodmap=node(ns,"ShaderNodeVectorMath",-720,40)
        woodmap.operation="MULTIPLY"
        woodmap.inputs[1].default_value=(.035,1.0,.83)
        lk.new(vector,woodmap.inputs[0])
        grain=node(ns,"ShaderNodeTexNoise",-470,170)
        grain.inputs["Scale"].default_value=92.0
        grain.inputs["Detail"].default_value=3.2
        grain.inputs["Roughness"].default_value=.53
        lk.new(woodmap.outputs["Vector"],grain.inputs["Vector"])
        # Secondary non-harmonic band width removes visual repetition.
        fine=node(ns,"ShaderNodeTexNoise",-450,-85)
        fine.inputs["Scale"].default_value=238.0
        fine.inputs["Detail"].default_value=2.5
        lk.new(woodmap.outputs["Vector"],fine.inputs["Vector"])
        blend=node(ns,"ShaderNodeMixRGB",-190,160)
        blend.blend_type="MIX";blend.inputs[0].default_value=.17
        lk.new(grain.outputs["Fac"],blend.inputs[1])
        lk.new(fine.outputs["Fac"],blend.inputs[2])
        shades={"oak":("#AD8658","#D3AF80"),
                "walnut":("#543924","#8B6247"),
                "dark_wood":("#333830","#535649")}[name]
        color=node(ns,"ShaderNodeValToRGB",70,175)
        color.color_ramp.elements[0].position=.32
        color.color_ramp.elements[0].color=rgba(shades[0])
        color.color_ramp.elements[1].position=.70
        color.color_ramp.elements[1].color=rgba(shades[1])
        lk.new(blend.outputs["Color"],color.inputs["Fac"])
        poremap=node(ns,"ShaderNodeVectorMath",-370,-330)
        poremap.operation="MULTIPLY";poremap.inputs[1].default_value=(.075,1.0,.9)
        lk.new(vector,poremap.inputs[0])
        pores=node(ns,"ShaderNodeTexNoise",-130,-230)
        pores.inputs["Scale"].default_value=850.0
        pores.inputs["Detail"].default_value=2.0
        lk.new(poremap.outputs["Vector"],pores.inputs["Vector"])
        # 2026-11-12 task23 P3 (QA ns26-002/003/004/005: wood read as soft blurred streaks, no pores):
        # crisp latewood lines ~3.5 mm apart along the grain (Wave BANDS across the grain, gently
        # distorted along it) and dark open-pore flecks are multiplied into the colour; the low
        # frequency figure above stays. Colour multipliers are per species so walnut stays warm.
        late=node(ns,"ShaderNodeTexWave",-470,420);late.wave_type="BANDS";late.bands_direction="Y"
        late.inputs["Scale"].default_value=90.0;late.inputs["Distortion"].default_value=5.0
        late.inputs["Detail"].default_value=2.5;late.inputs["Detail Scale"].default_value=1.2
        lk.new(woodmap.outputs["Vector"],late.inputs["Vector"])
        lines=node(ns,"ShaderNodeValToRGB",-200,420);lines.color_ramp.interpolation="EASE"
        mult={"oak":("#B89A7E","#C9AE96"),"walnut":("#9C8A7C","#B5A291"),"dark_wood":("#A29C92","#B8B2A8")}[name]
        lines.color_ramp.elements[0].position=.0;lines.color_ramp.elements[0].color=rgba(mult[0])
        lines.color_ramp.elements[1].position=.16;lines.color_ramp.elements[1].color=(1,1,1,1)
        lk.new(late.outputs["Fac"],lines.inputs["Fac"])
        flecks=node(ns,"ShaderNodeValToRGB",60,-40)
        flecks.color_ramp.elements[0].position=.60;flecks.color_ramp.elements[0].color=(1,1,1,1)
        flecks.color_ramp.elements[1].position=.74;flecks.color_ramp.elements[1].color=rgba(mult[1])
        lk.new(pores.outputs["Fac"],flecks.inputs["Fac"])
        m1=node(ns,"ShaderNodeMix",280,260);m1.data_type="RGBA";m1.blend_type="MULTIPLY"
        m1.inputs["Factor"].default_value=1.0
        lk.new(color.outputs["Color"],m1.inputs[6]);lk.new(lines.outputs["Color"],m1.inputs[7])
        m2=node(ns,"ShaderNodeMix",420,200);m2.data_type="RGBA";m2.blend_type="MULTIPLY"
        m2.inputs["Factor"].default_value=1.0
        lk.new(m1.outputs[2],m2.inputs[6]);lk.new(flecks.outputs["Color"],m2.inputs[7])
        lk.new(m2.outputs[2],p.inputs["Base Color"])
        bump=node(ns,"ShaderNodeBump",270,-250)
        bump.inputs["Strength"].default_value=.10
        bump.inputs["Distance"].default_value=.00009
        lk.new(pores.outputs["Fac"],bump.inputs["Height"])
        lk.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m
    if name in ("linen","linen_oat","linen_sheer","sofa_fabric","fabric_clay","fabric_ochre","fabric_ink","fabric_blush"):
        # Thread warp/weft with low-amplitude deterministic irregularity.
        # Each axis sees a different scale to avoid perfect graph-paper squares.
        is_linen=name in ("linen","linen_oat","linen_sheer")
        pitch=196.0 if is_linen else 135.0
        warp_noise=node(ns,"ShaderNodeTexNoise",-840,-260)
        warp_noise.inputs["Scale"].default_value=29.0
        warp_noise.inputs["Detail"].default_value=3.5
        lk.new(vector,warp_noise.inputs["Vector"])
        noise_shift=node(ns,"ShaderNodeVectorMath",-670,-280)
        noise_shift.operation="MULTIPLY"
        noise_shift.inputs[1].default_value=(.0012,.0008,.0010)
        lk.new(warp_noise.outputs["Color"],noise_shift.inputs[0])
        threadcoord=node(ns,"ShaderNodeVectorMath",-510,-270)
        threadcoord.operation="ADD"
        lk.new(vector,threadcoord.inputs[0])
        lk.new(noise_shift.outputs["Vector"],threadcoord.inputs[1])
        fibres=[]
        for idx,axis in enumerate(("X","Y","Z")):
            wave=node(ns,"ShaderNodeTexWave",-500,260-idx*170)
            wave.wave_type="BANDS";wave.bands_direction=axis
            wave.inputs["Scale"].default_value=pitch*(1+.045*idx)
            wave.inputs["Distortion"].default_value=.21
            wave.inputs["Detail"].default_value=3.0
            lk.new(threadcoord.outputs["Vector"],wave.inputs["Vector"])
            fibres.append(wave.outputs["Fac"])
        # Pair-wise crossovers on 3 axis orientations; physically different threads
        # can occur on the upper face and vertical cuts of upholstered items.
        cross=node(ns,"ShaderNodeMath",-260,140);cross.operation="MULTIPLY"
        lk.new(fibres[0],cross.inputs[0]);lk.new(fibres[1],cross.inputs[1])
        vertical=node(ns,"ShaderNodeMath",-260,-70);vertical.operation="MULTIPLY"
        lk.new(fibres[0],vertical.inputs[0]);lk.new(fibres[2],vertical.inputs[1])
        orient=node(ns,"ShaderNodeSeparateXYZ",-430,-470)
        lk.new(geo.outputs["Normal"],orient.inputs["Vector"])
        up=node(ns,"ShaderNodeMath",-250,-470);up.operation="ABSOLUTE"
        lk.new(orient.outputs["Z"],up.inputs[0])
        mixed=node(ns,"ShaderNodeMixRGB",-70,160)
        lk.new(up.outputs[0],mixed.inputs[0])
        lk.new(vertical.outputs[0],mixed.inputs[1])
        lk.new(cross.outputs[0],mixed.inputs[2])
        colors={
            "linen":("#AB9679","#D5C3A6"),
            "linen_oat":("#AB9679","#D5C3A6"),
            "linen_sheer":("#D4C8B3","#ECE1D3"),
            "sofa_fabric":("#697A60","#A6B499"),
            "fabric_clay":("#985A47","#C99173"),
            "fabric_ochre":("#976D30","#CC9B55"),
            "fabric_ink":("#394755","#637386"),
            "fabric_blush":("#B98579","#DEB2A3")
        }[name]
        ramp=node(ns,"ShaderNodeValToRGB",150,145)
        ramp.color_ramp.elements[0].position=.22
        ramp.color_ramp.elements[0].color=rgba(colors[0])
        ramp.color_ramp.elements[1].position=.64
        ramp.color_ramp.elements[1].color=rgba(colors[1])
        lk.new(mixed.outputs["Color"],ramp.inputs["Fac"])
        lk.new(ramp.outputs["Color"],p.inputs["Base Color"])
        p.inputs["Sheen Weight"].default_value=.2
        stronger_weave = name in ("linen", "linen_oat", "sofa_fabric", "fabric_ochre")
        if stronger_weave:
            # Emphasize thread crossovers while keeping the physical pitch.
            ramp.color_ramp.elements[0].position = .16
            ramp.color_ramp.elements[1].position = .49
            p.inputs["Sheen Tint"].default_value = rgba(colors[1])
        bump=node(ns,"ShaderNodeBump",315,-205)
        bump.inputs["Strength"].default_value=.46 if stronger_weave else .3
        bump.inputs["Distance"].default_value=.00016 if is_linen else .00026
        lk.new(mixed.outputs["Color"],bump.inputs["Height"])
        lk.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m
    if name.startswith("wool_rug") or name=="jute_rug":
        # 2026-11-11 P1: the former 0.4 mm noise made rugs read as flat painted boards at any
        # normal viewing distance. Wool: heathered yarn mottling (~5 cm) x tufts (~3 mm cells,
        # darker between tufts) with a 1.5 mm pile bump. Jute: braided rows (~8 x 5 mm).
        dark,light={"wool_rug":("#C4B59A","#EDE3D1"),"wool_rug_clay":("#9C6247","#C69072"),
                    "wool_rug_sage":("#838C72","#B1B9A2"),"wool_rug_charcoal":("#45433F","#6E6C66"),
                    "jute_rug":("#8E7350","#CDB48C")}[name]
        mottle=node(ns,"ShaderNodeTexNoise",-700,260)
        mottle.inputs["Scale"].default_value=18.0;mottle.inputs["Detail"].default_value=4.0
        mottle.inputs["Roughness"].default_value=.6
        lk.new(vector,mottle.inputs["Vector"])
        if name=="jute_rug":
            rows=node(ns,"ShaderNodeTexWave",-700,40);rows.wave_type="BANDS";rows.bands_direction="X"
            rows.inputs["Scale"].default_value=39.0;rows.inputs["Distortion"].default_value=1.2
            rows.inputs["Detail"].default_value=2.0
            lk.new(vector,rows.inputs["Vector"])
            cols=node(ns,"ShaderNodeTexWave",-700,-160);cols.wave_type="BANDS";cols.bands_direction="Y"
            cols.inputs["Scale"].default_value=63.0;cols.inputs["Distortion"].default_value=.8
            lk.new(vector,cols.inputs["Vector"])
            pile=node(ns,"ShaderNodeMath",-470,-40);pile.operation="MULTIPLY"
            lk.new(rows.outputs["Fac"],pile.inputs[0]);lk.new(cols.outputs["Fac"],pile.inputs[1])
            height=pile.outputs[0];bump_d=.0010
        else:
            vor=node(ns,"ShaderNodeTexVoronoi",-700,40)
            vor.inputs["Scale"].default_value=330.0;vor.inputs["Randomness"].default_value=.85
            lk.new(vector,vor.inputs["Vector"])
            tuft=node(ns,"ShaderNodeMath",-470,-40);tuft.operation="POWER"
            tuft.inputs[1].default_value=.55
            lk.new(vor.outputs["Distance"],tuft.inputs[0])
            inv=node(ns,"ShaderNodeMath",-300,-40);inv.operation="SUBTRACT";inv.inputs[0].default_value=1.0
            lk.new(tuft.outputs[0],inv.inputs[1])
            height=inv.outputs[0];bump_d=.0015
        mix=node(ns,"ShaderNodeMixRGB",-150,160);mix.blend_type="MIX";mix.inputs[0].default_value=.45
        lk.new(mottle.outputs["Fac"],mix.inputs[1]);lk.new(height,mix.inputs[2])
        ramp=node(ns,"ShaderNodeValToRGB",60,160)
        ramp.color_ramp.elements[0].position=.25;ramp.color_ramp.elements[0].color=rgba(dark)
        ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=rgba(light)
        lk.new(mix.outputs["Color"],ramp.inputs["Fac"]);lk.new(ramp.outputs["Color"],p.inputs["Base Color"])
        # Low sheen: white sheen dominated at the grazing angles rugs are seen from and bleached the
        # colour (jute turned grey in the 45 cm material check).
        if name != "jute_rug":
            p.inputs["Sheen Weight"].default_value = .29
            p.inputs["Sheen Tint"].default_value = rgba(light)
            p.inputs["Sheen Roughness"].default_value = .75
        bump=node(ns,"ShaderNodeBump",300,-200)
        bump.inputs["Strength"].default_value=.6;bump.inputs["Distance"].default_value=bump_d
        lk.new(height,bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m
    if name=="marble_white":
        # 2026-11-12 task23: polished white marble = soft cloudy ground (~6 cm) crossed by thin,
        # noise-distorted grey veins (Wave BANDS, high distortion), with a very light polish bump.
        cloud=node(ns,"ShaderNodeTexNoise",-700,260)
        cloud.inputs["Scale"].default_value=16.0;cloud.inputs["Detail"].default_value=4.0
        cloud.inputs["Roughness"].default_value=.55
        lk.new(vector,cloud.inputs["Vector"])
        ground=node(ns,"ShaderNodeValToRGB",-450,260)
        ground.color_ramp.elements[0].position=.25;ground.color_ramp.elements[0].color=rgba("#DCD7CE")
        ground.color_ramp.elements[1].position=.80;ground.color_ramp.elements[1].color=rgba("#F4F1EB")
        lk.new(cloud.outputs["Fac"],ground.inputs["Fac"])
        vein=node(ns,"ShaderNodeTexWave",-700,0);vein.wave_type="BANDS";vein.bands_direction="DIAGONAL"
        vein.inputs["Scale"].default_value=1.6;vein.inputs["Distortion"].default_value=11.0
        vein.inputs["Detail"].default_value=6.0;vein.inputs["Detail Scale"].default_value=1.4
        lk.new(vector,vein.inputs["Vector"])
        line=node(ns,"ShaderNodeValToRGB",-450,0)
        line.color_ramp.interpolation="EASE"
        line.color_ramp.elements[0].position=.0;line.color_ramp.elements[0].color=rgba("#8E8A84")
        line.color_ramp.elements[1].position=.07;line.color_ramp.elements[1].color=(1,1,1,1)
        lk.new(vein.outputs["Fac"],line.inputs["Fac"])
        mix=node(ns,"ShaderNodeMix",-180,160);mix.data_type="RGBA";mix.blend_type="MULTIPLY"
        mix.inputs["Factor"].default_value=1.0
        lk.new(ground.outputs["Color"],mix.inputs[6]);lk.new(line.outputs["Color"],mix.inputs[7])
        lk.new(mix.outputs[2],p.inputs["Base Color"])
        bump=node(ns,"ShaderNodeBump",260,-160)
        bump.inputs["Strength"].default_value=.05;bump.inputs["Distance"].default_value=.00003
        lk.new(cloud.outputs["Fac"],bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m
    if name=="brass":
        # Tangential brushed lines: stretched Y-axis micro-grooves, not sand grain.
        p.inputs["Anisotropic"].default_value=.76
        p.inputs["Anisotropic Rotation"].default_value=.06
        p.inputs["Roughness"].default_value=.24
        stretched=node(ns,"ShaderNodeVectorMath",-740,-80)
        stretched.operation="MULTIPLY";stretched.inputs[1].default_value=(1.0,.018,.09)
        lk.new(vector,stretched.inputs[0])
        fine=node(ns,"ShaderNodeTexNoise",-490,30)
        fine.inputs["Scale"].default_value=560.0
        fine.inputs["Detail"].default_value=2.0
        fine.inputs["Roughness"].default_value=.35
        lk.new(stretched.outputs["Vector"],fine.inputs["Vector"])
        lines=node(ns,"ShaderNodeValToRGB",-230,130)
        lines.color_ramp.elements[0].position=.18
        lines.color_ramp.elements[0].color=rgba("#D5B15F")
        lines.color_ramp.elements[1].position=.83
        lines.color_ramp.elements[1].color=rgba("#F1D17F")
        lk.new(fine.outputs["Fac"],lines.inputs["Fac"])
        lk.new(lines.outputs["Color"],p.inputs["Base Color"])
        bump=node(ns,"ShaderNodeBump",260,-160)
        bump.inputs["Strength"].default_value=.07
        bump.inputs["Distance"].default_value=.000014
        lk.new(fine.outputs["Fac"],bump.inputs["Height"])
        lk.new(bump.outputs["Normal"],p.inputs["Normal"])
        return m
    else:
        # Mapping in actual metres; sub-mm weave is visible in closeups, not exaggerated.
        tex=node(ns,"ShaderNodeTexNoise",-500,120)
        tex.inputs["Scale"].default_value=FESTIVE_TEX[name][0] if name in FESTIVE_TEX else {"linen":1450,"linen_oat":1450,"sofa_fabric":690,"fabric_clay":690,"ceramic":950,"brass":340,"wall_paint":380,"cotton_white":1600,"metal_dark":340,"ceramic_sage":950,"lacquer_cream":520,"lacquer_sage":520,"travertine":38,"wool_rug":260,"wool_rug_clay":260,"wool_rug_sage":260,"wool_rug_charcoal":260,"jute_rug":170,"terracotta":620,"soil":240,"leaf_green":900,"leaf_dark":900,"leaf_sage":900,"leaf_olive":900,"stem_green":900,"petal_blush":1100,"ceramic_charcoal":950,"book_paper":1800,"book_cloth_sage":1300,"book_cloth_clay":1300,"book_cloth_oat":1300,"book_cloth_charcoal":1300,"book_cloth_ink":1300,"book_cloth_ochre":1300,"book_cloth_cream":1300,"fabric_ochre":900,"fabric_ink":900,"velvet_rust":2200,"wool_knit_oat":310,"wool_knit_charcoal":310,"stainless":420,"metal_light":420,"stone_light":48,"concrete":75,"rubber_black":180,"vinyl_charcoal":220,"woven_binding_ink":900}[name]
        tex.inputs["Detail"].default_value=2
        tex.inputs["Roughness"].default_value=.55
        lk.new(vector,tex.inputs["Vector"])
        dark,light=FESTIVE_TEX[name][1:3] if name in FESTIVE_TEX else {
            "linen":("#C8B89E","#E3D4BE"),
            "linen_oat":("#C8B89E","#E3D4BE"),
            "sofa_fabric":("#77826D","#9AA48A"),
            "fabric_clay":("#A96249","#C78364"),
            "ceramic":("#CFC7BA","#F2E9D9"),
            "brass":("#97743F","#C9A96F"),
            "wall_paint":("#ECE5D9","#F5EFE6"),
            "cotton_white":("#E4DDD1","#F7F3EC"),
            "metal_dark":("#3E3D37","#56554D"),
            "ceramic_sage":("#7F8B74","#A2AD95"),
            "lacquer_cream":("#E2D9C8","#F2EBDD"),
            "lacquer_sage":("#838F79","#97A28D"),
            "travertine":("#C9B898","#E6DAC4"),
            "wool_rug":("#CDBFA6","#E8DDCA"),
            "wool_rug_clay":("#A26A4E","#C38A6B"),
            "wool_rug_sage":("#8A9379","#AAB39C"),
            "wool_rug_charcoal":("#4C4A45","#6A6862"),
            "jute_rug":("#A2875F","#CBB28B"),
            "terracotta":("#A3603F","#C4835F"),"soil":("#3A2E23","#5A4938"),
            "leaf_green":("#4C5E37","#627548"),"leaf_dark":("#35452B","#48593B"),"leaf_sage":("#7B8C74","#94A48C"),
            "leaf_olive":("#62683B","#7A804D"),"stem_green":("#5E6A3F","#788552"),"petal_blush":("#D8B1A0","#EBCDBF"),
            "ceramic_charcoal":("#4A4844","#605E58"),"book_paper":("#E3D9C4","#F4ECDC"),
            "book_cloth_sage":("#808C74","#97A38B"),"book_cloth_clay":("#A3654F","#BC7C65"),
            "book_cloth_oat":("#CABA9C","#E0D2B7"),"book_cloth_charcoal":("#45433F","#57554F"),
            "book_cloth_ink":("#414B55","#535F6A"),"book_cloth_ochre":("#B0874A","#C9A15D"),
            "book_cloth_cream":("#E3DBCA","#F4EEE2"),
            "fabric_ochre":("#AD7A33","#CF9C52"),"fabric_ink":("#434D5A","#5A6675"),"velvet_rust":("#8A4D32","#AE6A4A"),"wool_knit_oat":("#C5B79E","#E8DECC"),"wool_knit_charcoal":("#4D4B47","#6C6A64"),"stainless":("#B5B4AF","#D6D5D1"),
            "metal_light":("#A9A8A2","#CFCEC8"),"stone_light":("#C5B9A6","#E3DACB"),"concrete":("#8F8C85","#B8B5AE"),
            "rubber_black":("#1F2225","#2B2E31"),"vinyl_charcoal":("#303338","#414448"),"woven_binding_ink":("#293440","#414E5A")
        }[name]
        strength=FESTIVE_TEX[name][3] if name in FESTIVE_TEX else {"linen":.00015,"linen_oat":.00015,"sofa_fabric":.00028,"fabric_clay":.00028,"ceramic":.00008,"brass":.00004,"wall_paint":.00007,"cotton_white":.00012,"metal_dark":.00004,"ceramic_sage":.00008,"lacquer_cream":.00005,"lacquer_sage":.00005,"travertine":.00010,"wool_rug":.0006,"wool_rug_clay":.0006,"wool_rug_sage":.0006,"wool_rug_charcoal":.0006,"jute_rug":.0007,"terracotta":.00035,"soil":.0008,"leaf_green":.00010,"leaf_dark":.00010,"leaf_sage":.00010,"leaf_olive":.00010,"stem_green":.00010,"petal_blush":.00010,"ceramic_charcoal":.00008,"book_paper":.00010,"book_cloth_sage":.00020,"book_cloth_clay":.00020,"book_cloth_oat":.00020,"book_cloth_charcoal":.00020,"book_cloth_ink":.00020,"book_cloth_ochre":.00020,"book_cloth_cream":.00020,"fabric_ochre":0.00025,"fabric_ink":0.00025,"velvet_rust":8e-05,"wool_knit_oat":0.0009,"wool_knit_charcoal":0.0009,"stainless":3e-05,"metal_light":3e-05,"stone_light":.00014,"concrete":.00040,"rubber_black":.000025,"vinyl_charcoal":.000035,"woven_binding_ink":.00018}[name]
    ramp=node(ns,"ShaderNodeValToRGB",-240,140)
    ramp.color_ramp.elements[0].position=.20
    ramp.color_ramp.elements[0].color=rgba(dark)
    ramp.color_ramp.elements[1].position=.8
    ramp.color_ramp.elements[1].color=rgba(light)
    lk.new(tex.outputs["Fac"],ramp.inputs["Fac"])
    if name in ("ceramic","ceramic_sage","ceramic_charcoal","ceramic_white"):
        # 2026-11-11 P2 (audit: glaze too uniform): a soft centimetre-scale variation in glaze
        # thickness (+/-4 % value) on top of the fine speckle, so a glazed surface is not one flat tone.
        pool=node(ns,"ShaderNodeTexNoise",-500,-120)
        pool.inputs["Scale"].default_value=22;pool.inputs["Detail"].default_value=1.5
        lk.new(vector,pool.inputs["Vector"])
        tone=node(ns,"ShaderNodeValToRGB",-240,-60)
        tone.color_ramp.elements[0].position=.3;tone.color_ramp.elements[0].color=(.92,.92,.92,1)
        tone.color_ramp.elements[1].position=.7;tone.color_ramp.elements[1].color=(1.0,1.0,1.0,1)
        lk.new(pool.outputs["Fac"],tone.inputs["Fac"])
        mix=node(ns,"ShaderNodeMix",20,140);mix.data_type="RGBA";mix.blend_type="MULTIPLY"
        mix.inputs["Factor"].default_value=1.0
        lk.new(ramp.outputs["Color"],mix.inputs[6]);lk.new(tone.outputs["Color"],mix.inputs[7])
        lk.new(mix.outputs[2],p.inputs["Base Color"])
    else:
        lk.new(ramp.outputs["Color"],p.inputs["Base Color"])
    if name in ("lacquer_cream", "lacquer_sage"):
        p.inputs["Coat Weight"].default_value = .28
        p.inputs["Coat Roughness"].default_value = .26
    bump=node(ns,"ShaderNodeBump",290,-280)
    if name == "velvet_rust":
        strength = .00013
    bump.inputs["Strength"].default_value=.20 if name not in ("brass","metal_dark","stainless","metal_light") else .12
    bump.inputs["Distance"].default_value=strength
    if name == "velvet_rust":
        bump.inputs["Strength"].default_value = .27
    lk.new(tex.outputs["Fac"],bump.inputs["Height"])
    lk.new(bump.outputs["Normal"],p.inputs["Normal"])
    if name.startswith("leaf_") or name.startswith("petal_"):
        # Thin foliage transmits light: 30 % translucent (same colour) so undersides and
        # back-lit blades are not black; Principled stays the main reflective lobe.
        tr=node(ns,"ShaderNodeBsdfTranslucent",550,-320)
        lk.new(ramp.outputs["Color"],tr.inputs["Color"]);lk.new(bump.outputs["Normal"],tr.inputs["Normal"])
        mix=node(ns,"ShaderNodeMixShader",700,-120);mix.inputs["Fac"].default_value=.30
        lk.new(p.outputs["BSDF"],mix.inputs[1]);lk.new(tr.outputs["BSDF"],mix.inputs[2])
        lk.new(mix.outputs["Shader"],out.inputs["Surface"])
    return m

NAMES=["oak","walnut","linen","sofa_fabric","ceramic","glass","brass","wall_paint"]
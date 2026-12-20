# ARPG Damage Mechanics Comparison: Min-Max Damage Ranges

## Executive Summary

| Game | Damage Model | Min-Max Range | Roll Per Hit? | Crit Behavior | Excellent/Special Hits |
|------|-------------|---------------|---------------|---------------|------------------------|
| **MU Online** | Random(min, max) per hit | Core mechanic | Yes | Uses **MAX** only (~105-160%) | **Excellent** = MAX × 1.1 (110%), 10% chance |
| **Diablo 2** | Random(min, max) per hit | Core mechanic | Yes | **2×** rolled damage (CS) / 1.5× (DS) | N/A |
| **Path of Exile** | Random(min, max) per hit | Core mechanic | Yes, per damage type | **1.5×** base (configurable via multiplier) | Lucky/Unlucky (roll twice, take best/worst) |
| **Diablo Immortal** | **Single value** (no visible range) | Hidden/abstracted | No roll visible | **1.35×** base + crit damage mods | N/A (CR system replaces variance) |
| **Diablo 4** | Random(min, max) per hit | Weapon-based | Yes | **1.5×** + crit damage mods | Overpower (additive), Vulnerable (1.2×) |

---

## Detailed Mechanics by Game

### 1. MU Online (Your Target Style)

**Core Philosophy**: Min-max range IS the combat RNG. Hitting upper bound = "excellent play feel".

```
Normal DMG     = Random(Min_Atk, Max_Atk) + Skill_Dmg - Monster_Def
                × %Dmg_Increase × %Skill_Energy

Critical DMG   = (Max_Atk + Skill_Dmg - Monster_Def) × %Dmg_Increase × %Skill_Energy
                ≈ 105-160% of normal max (fixed, no roll)

Excellent DMG  = (Max_Atk + Skill_Dmg - Monster_Def) × 1.2 × %Dmg_Increase × %Skill_Energy
                = 110% of normal max (fixed, green numbers)

Ignore Defense = (Atk + Skill_Dmg) × %Dmg_Increase × %Skill_Energy  // Def = 0

Double Damage  = 2× whatever damage type triggered (normal/crit/excellent/ignore)
```

**Key Properties:**
- **Attack Power** = random integer between Min and Max **per hit**
- **Critical** always uses **Max_Atk** → guaranteed high damage, blue numbers
- **Excellent** always uses **Max_Atk × 1.1** → even higher, green numbers, 10% chance from excellent items
- **Luck option** (5% per piece) → Critical chance
- **Excellent Damage Rate** (10% on weapon/pendant) → Excellent chance
- **Ancient Sets** can add: Critical Rate, Excellent Rate, Double Damage Rate, Ignore Defense
- **Stat scaling**: Energy → %Skill_Dmg (varies by class: RF uses HP, GL uses Ene/AGI, etc.)

**Tradeoffs for MU-style:**
| Pros | Cons |
|------|------|
| Visceral "big number" moments (crit/excellent) | High variance frustrates progression planning |
| Simple to understand: min/max = your range | Min-max gap makes early game feel weak |
| Excellent items create clear BiS goals | PvP balance nightmare (ignore defense, reflect) |
| Server admins can tune via formulas | Formula varies wildly per private server |
| Attack speed = more rolls = more crits/excellent | Requires high attack speed to smooth variance |

---

### 2. Diablo 2 (Resurrected / Classic)

**Core Philosophy**: Weapon min-max is foundation; all % multipliers apply to **both** min and max separately.

```
Weapon Base    = Min_Base - Max_Base (e.g., 24-71 Berserker Axe)
Ethereal       = ×1.5 to both min/max (rounded down)
Weapon ED%     = ×(1 + ED/100) to both min/max
+Min/+Max Dmg  = Add flat to respective values (on weapon: before off-weapon ED)
+Damage        = Add flat to BOTH min and max (before off-weapon ED) ← Very powerful
Off-Weapon ED  = (Str/Dex + Skill ED + Aura ED + Charm ED) summed, then × to both
Deadly Strike  = 50% chance → 1.5× final damage
Critical Strike= ~5-100% chance → 2× final damage
```

**Critical Nuances:**
- Calculations done **twice** (once for min, once for max)
- If +Min pushes Min > Max: Max = Min + 1 (melee) / unchanged (ranged)
- Grief runeword (+400 Damage) is BiS because flat damage added **before** off-weapon ED multipliers
- Character screen **lies** (doesn't show +Damage, miscalculates off-weapon ED with +Min/+Max)

**Example (Berserker Axe, Ethereal, 15% ED, Grief +400):**
```
Base:          24-71
Ethereal:      36-106
Weapon ED 15%: 41-121
Grief +400:    441-521  (added before off-weapon ED!)
Off-weapon ED: ×(1 + Str/100 + SkillED + AuraED) → huge multiplier
```

---

### 3. Path of Exile (1 & 2)

**Core Philosophy**: Damage is a **pipeline** where min-max flows through conversion, then rolls at the end.

```
1. Base Damage        = Weapon Min-Max × Skill_Attack_Dmg%  (attacks)
                      = Skill_Gem_Min-Max                   (spells)
2. Added Flat Damage  = +Min to Min, +Max to Max (scaled by Damage Effectiveness)
3. Damage Conversion  = Physical → Lightning → Cold → Fire → Chaos (PoE1 order)
                      = Any → Any (PoE2, no fixed order)
4. Increased/Reduced  = Sum all % → single multiplier (additive)
5. More/Less          = Each multiplies independently (multiplicative)
6. Critical Strike    = 150% base multiplier (130% monsters) + Crit Multi
7. DAMAGE ROLL        = Random(Final_Min, Final_Max) **per hit, per damage type**
8. Lucky/Unlucky      = Roll twice, take higher/lower (applies to damage roll only)
9. Double/Triple      = Applied after all mitigation
```

**Key Properties:**
- **Each damage type rolls independently** (phys, fire, cold, lightning, chaos)
- **Lightning** = highest variance (e.g., 1-1000), **Cold** = lowest variance
- **Heft support** (PoE2): Only raises **maximum** Physical damage → average gain ~20% on typical range
- **Damage Effectiveness**: Skills only use % of added flat damage (e.g., 70% effectiveness = 70% of flat added)
- **No "excellent" tier** – variance is the mechanic; Lucky = "good variance control"

---

### 4. Diablo Immortal

**Core Philosophy**: **No visible min-max range**. Single "Damage" stat on character sheet. Variance abstracted into Crit/CR system.

```
Effective Damage = Base_Damage
                 × (1 + General_DMG%)      // Gear, paragon, resonance
                 × (1 + Legendary_DMG%)    // 1-2* gems (Berserker, Pain Clasp, Fervent Fang)
                 × (1 + Effects_DMG%)      // Buffs (Monk Sanctuary 35%, Mastermind 20%)
                 × (1 + Combat_DMG%)       // Skill damage %, conditional mods
                 × [1 + Crit_Chance × Crit_Damage]  // Crit scaling
```

**Key Properties:**
- **Base Damage** = sum of all flat sources (gear, tourmalines, main attr, paragon, horadrim, glove refinement)
- **Four multiplicative buckets** – each sums internally, then multiplies with others
- **Resonance** (5/5* gems) → only adds to **base damage of specific slots** → diminishing returns
- **Combat Rating (CR)** vs Enemy CR → damage dealt/taken modifier
  - Below recommended CR: -1% damage per CR point missing
  - Above: +1% damage per CR point (capped in PvP at 10%)
- **Crit**: Base 1.35× (Crusader banner) + gear crit damage
- **Primary Attribute**: Str/Int → +0.3 Damage per point (class-dependent)
- **No min-max roll** – damage feels consistent; "big numbers" come from crit stacking

---

### 5. Diablo 4

**Core Philosophy**: Weapon damage × Skill Value → multiplicative buckets → separate [x] sources.

```
Damage = Weapon_Damage × Skill_Value
       × Core_Stat_Factor
       × (1 + Additive_Bucket)           // All [+] summed: vuln, close, elite, elemental, etc.
       × (1 + Damage_Bucket)             // All Damage + Dmg_Type + Weapon_Gem summed
       × Separate_[x]_Sources            // Aspects, Uniques, Paragon nodes (each multiplies)
       × Crit_Factor                     // 1.5× base + Crit_Dmg% (on crit only)
       × Vulnerable_Factor               // 1.2× base + Vuln% (vs Vulnerable only)
       × Overpower_Factor                // (HP + Fortify) × Overpower% (additive, can crit)
```

**Key Properties:**
- **Additive Bucket**: ONE bucket for all [+] sources (Crit Dmg [+], Vuln Dmg [+], Elemental [+], etc.)
- **Multiplicative Bucket**: All Damage% + Damage Type% + Weapon Gem% summed, then ×
- **Separate [x]**: Each unique source multiplies independently (high value)
- **Crit**: Base 1.5×, yellow numbers, can Overpower (orange = crit + overpower)
- **Overpower**: 3% base chance, additive damage = (HP + Fortify) × Overpower%
- **Weapon Damage** still has min-max, rolled per hit

---

## Tradeoff Analysis Table

| Dimension | MU Online | Diablo 2 | Path of Exile | Diablo Immortal | Diablo 4 |
|-----------|-----------|----------|---------------|-----------------|----------|
| **Min-Max Visibility** | Core UI (Character window) | Core UI (Weapon + Char screen) | Core UI (Weapon, Skill, Char screen) | **Hidden** (single Damage stat) | Core UI (Weapon) |
| **Roll Granularity** | Per hit, single value | Per hit, min & max separately | Per hit, **per damage type** | No roll (deterministic × crit) | Per hit |
| **Crit Mechanic** | Uses **Max** only (fixed) | 2× rolled damage (CS) / 1.5× (DS) | 1.5× base + Crit Multi (configurable) | 1.35× base + Crit Dmg mods | 1.5× base + Crit Dmg% |
| **"Excellent" Tier** | **Yes**: Max × 1.1 (10% chance) | No | No (Lucky = variance control) | No | No (Overpower = separate) |
| **Variance Source** | Min-Max gap + Crit/Excellent RNG | Min-Max gap + Crit RNG | Min-Max gap + Lucky/Unlucky + Crit | Crit Chance × Crit Damage | Min-Max + Crit + Overpower + Vuln |
| **Flat vs % Balance** | Flat (Min/Max) → % (Dmg%) → % (Skill%) | Flat added early → % multiplies all | Flat added early → Inc (add) → More (mult) | All flat → 4× multiplicative buckets | Flat (weapon) → Add bucket → Mult bucket → [x] |
| **Progression Feel** | "Chase upper bound" | "Chase flat +ED before multipliers" | "Chase More multipliers, Lucky" | "Chase CR, Crit, 4 buckets" | "Chase [x] sources, Vuln uptime" |
| **PvP Balance** | Nightmare (Ignore Def, Reflect) | Complex (DR%, absorb, length) | Complex (suppression, ailments) | CR-gated (PvP CR capped 10%) | Balanced (diminishing returns) |
| **Server/Build Variance** | **Extreme** (private server formulas) | Fixed (Blizzard formula) | Fixed (GGG formula) | Fixed (Blizzard) | Fixed (Blizzard) |
| **Mobile Suitability** | High (auto-battle, simple math) | Medium (complex calc) | Low (complex pipeline) | **High** (built for mobile) | Medium |
| **Damage Formula Transparency** | Low (server-dependent) | Medium (docs exist, char screen lies) | High (wiki, calc tools) | Medium (community reverse-engineered) | High (dev blogs, tools) |

---

## What "500-1000 Damage" Means in Each Game

| Game | Interpretation of 500-1000 |
|------|---------------------------|
| **MU Online** | Your **Attack Power** range. Normal hit = random(500,1000). Crit = 1000. Excellent = 1100. With 10% excellent + 5% crit: 15% of hits are 1000-1100. |
| **Diablo 2** | Your **final weapon damage** after all +Min/+Max/ED. Each hit rolls 500-1000. Crit = 2× rolled value (1000-2000). DS = 1.5× (750-1500). |
| **Path of Exile** | Your **final hit damage range** after conversion, Inc, More. Each damage type rolls independently. Lightning 500-1000 ≠ Cold 500-1000. Lucky = roll twice, take max. |
| **Diablo Immortal** | **Not shown**. Your "Damage" stat might be ~50,000. A 500-1000 weapon contributes to Base Damage. Actual hit = Base × 4 buckets × (1 + CritChance×CritDmg). |
| **Diablo 4** | Your **weapon damage** range. Skill Value (e.g., 240%) × Core Stat × buckets determines final. Hit rolls 500-1000 × all multipliers. |

---

## Recommendations for Your MU-Style Mobile Game

### If You Want **True MU Feel** (High Variance, Exciting Spikes)

```
Weapon: Min_Dmg - Max_Dmg (e.g., 500-1000)
Normal Hit:     Random(Min, Max)
Critical Hit:   Max_Dmg × (1 + Crit_Dmg_Bonus%)     // Blue, fixed high
Excellent Hit:  Max_Dmg × Excellent_Multiplier      // Green, 1.1-1.2×
Double Hit:     2× (Normal or Crit or Excellent)
Ignore Def:     (Atk + Skill) × Multipliers         // Cyan, Def = 0

Stats:
- Str/Agi → +Min_Dmg, +Max_Dmg (flat)
- Energy → +Skill_Dmg% (per class formula)
- Luck (item opt) → +Crit_Chance%
- Excellent Rate (item opt) → +Excellent_Chance%
- Ancient Sets → +Crit%, +Excellent%, +Double%, +IgnoreDef%
```

**Mobile Tweaks:**
- Show **damage color** + **number** (gold/blue/green/cyan)
- Auto-target nearest → tap to skill → visual feedback = "arcade feel"
- **Attack Speed** = rolls/second → more chances for crit/excellent
- **MU Helper** (auto-battle) → needs to show DPS estimate: `Avg = (Min+Max)/2 × (1 + Crit%×0.6 + Exc%×0.1)`

### If You Want **Predictable Progression** (PoE/D4 Style)

```
Weapon: Min_Dmg - Max_Dmg
Pipeline:
  Base = Weapon × Skill%
  +Flat = Gear/Passives (scaled by Effectiveness)
  × Increased = Sum of all %Inc (additive)
  × More = Each More% multiplies
  → Final Min, Final Max
  → Roll per hit, per damage type
  → Crit = ×(1.5 + CritMulti%)
  → Lucky = Roll twice, take best
```

**Mobile Tweaks:**
- Simplify to 3 damage types (Physical, Elemental, Chaos)
- Show **DPS** not min-max in char screen
- "Lucky" as a rare gem/keystone → "smooths your damage"

### Hybrid Approach (Recommended for Mobile MU-Style)

| Layer | Mechanic | Why |
|-------|----------|-----|
| **Weapon** | Min-Max range | Core MU identity |
| **Flat Stats** | Str→+Min/Max, Ene→+Skill% | Clear stat goals |
| **% Multipliers** | Gear/Set/Bonus → single "Dmg%" bucket | Easy to understand |
| **Roll** | Per hit, single value (not per type) | Mobile perf, simpler |
| **Crit** | Uses Max × (1 + CritDmg%) | Guaranteed "big number" |
| **Excellent** | Uses Max × ExcellentMult (1.1-1.3) | Green numbers = dopamine |
| **Double/Ignore** | Separate % chances, stack with Crit/Exc | Build variety |
| **Lucky** | Rare: roll twice, take max | Variance control for endgame |
| **Display** | Color-coded numbers + DPS estimate | Mobile clarity |

---

## Implementation Checklist

- [ ] Define weapon Min/Max ranges per tier (L1-L400+)
- [ ] Implement damage roll: `Random(Min, Max)` per hit
- [ ] Crit = `Max × (1 + CritDmg%)` with % chance from Luck
- [ ] Excellent = `Max × ExcellentMult` with % from Excellent Rate
- [ ] Double = `2×` triggered damage (crit/excellent/normal/ignore)
- [ ] Ignore Defense = bypass monster Def (PvM) / player Def (PvP)
- [ ] Stat→Damage mapping: Str/Agi flat, Ene %Skill
- [ ] Color-coded damage numbers (Gold/Blue/Green/Cyan/Red/Purple/Grey)
- [ ] DPS estimate for auto-battle: `Avg × APS × (1 + Crit%×CritMult + Exc%×ExcMult)`
- [ ] PvP damage reduction formula (level diff, DR%, IgnoreDef interaction)
- [ ] Ancient Set bonuses: Crit%, Excellent%, Double%, IgnoreDef%
- [ ] Harmony options: Min/Max flat, CritDmg flat, ExcDmg flat, SD bypass

---

## References

- MU Online: muonlinefanz.com, dammemu.com, wiki.infinitymu.net, mucustoms.com
- Diablo 2: d2runewizard.com, maxroll.gg, planetdiablo.eu
- Path of Exile: poewiki.net, poe2wiki.net, mobalytics.gg
- Diablo Immortal: Reddit r/DiabloImmortal (Auroth, Indez, Habonis), raiddex.com, wowhead.com
- Diablo 4: d4guides.gg, hardcoregamer.com, Blizzard dev blogs
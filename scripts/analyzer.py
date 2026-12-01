#!/usr/bin/env python3
"""BloxCine Pro Studio v4.1 — Master Story Analyzer, Auto-Standardizer (--fix),
Kallaway/Phase-2 Retention Checker & 5-Question Monetization-Safe ("All 5 = NO") Auditor.

Usage:
  python3 scripts/analyzer.py <project_or_story.json> [--fix] [--history <dir>] [--json]
"""
import argparse, copy, json, os, re, sys

VALID_SETS = {
    'plaza', 'bedroom', 'classroom', 'kitchen', 'street', 'beach', 'office', 'farm', 'clinic', 'studio',
    'hallway', 'alley', 'rooftop', 'bunker', 'forest', 'courtroom'
}
V4_SETS = {'hallway', 'alley', 'rooftop', 'bunker', 'forest', 'courtroom'}

VALID_MOODS = {'day', 'sunset', 'night', 'horror', 'bloodmoon', 'storm', 'cyberpunk', 'golden', 'noir'}
V4_MOODS = {'horror', 'bloodmoon', 'storm', 'cyberpunk', 'golden', 'noir'}

VALID_THEMES = {'pill', 'neon', 'cinema', 'comic', 'classic'}

VALID_PRESETS = {
    'kid', 'girl', 'boy', 'dad', 'mom', 'grandma', 'grandpa', 'teacher', 'mayor', 'boss', 'worker',
    'chef', 'doctor', 'dentist', 'cop', 'farmer', 'gamer', 'noob', 'king', 'robot', 'villain',
    'protagonist', 'bully', 'popular_girl', 'detective', 'shadow_figure', 'billionaire', 'streamer',
    'principal', 'ghost'
}
V4_PRESETS = {
    'protagonist', 'bully', 'popular_girl', 'detective', 'shadow_figure', 'billionaire', 'streamer',
    'principal', 'ghost'
}


EXPR_ALIASES = {
    'confident': 'proud', 'cool': 'smirk', 'evil': 'menacing', 'creepy': 'menacing',
    'anxious': 'nervous', 'worried': 'nervous', 'paranoid': 'terrified', 'fear': 'terrified',
    'panicked': 'terrified', 'dissociated': 'blank', 'numb': 'blank', 'empty': 'blank',
    'shocked': 'shock', 'stunned': 'shock', 'mad': 'furious', 'serious': 'cold',
    'calm': 'cold', 'focused': 'determined', 'crying': 'cry', 'happy_smile': 'happy',
}
MOVE_ALIASES = {
    'orbit': 'orbit-left', 'zoom': 'push', 'zoom-in': 'push', 'zoom-out': 'pull',
    'dolly': 'push', 'pan': 'drift',
}
ACTION_ALIASES = {
    'tremble': 'shake', 'shiver': 'shake', 'scared': 'shake', 'lean': 'nod', 'stare': 'look',
}

VALID_EXPRESSIONS = {
    'smile', 'grin', 'happy', 'laugh', 'smirk', 'surprised', 'shock', 'scared', 'sad', 'cry', 'angry',
    'furious', 'sleepy', 'asleep', 'yawn', 'strain', 'sus', 'love', 'dead', 'wink', 'nervous', 'blank',
    'dizzy', 'cheeky', 'tired', 'determined', 'proud',
    'menacing', 'terrified', 'plotting', 'heartbreak', 'suspicious', 'cold', 'smug', 'desperate', 'possessed'
}

def plain(text):
    return (text or '').replace('*', '')

def est_line(text, speed=1.0):
    p = plain(text).strip()
    if not p:
        return 0.5
    words = len(p.split())
    d = 0.1 + words * 0.25
    if re.search(r'[.!?]["\']?$', p):
        d += 0.12
    if re.search(r'(\.\.\.|…)$', p):
        d += 0.2
    if p.endswith(','):
        d += 0.05
    return max(0.32, d) / speed

def resolve_story_path(target):
    p = os.path.abspath(target)
    if os.path.isdir(p):
        p = os.path.join(p, 'story.json')
    if not os.path.exists(p):
        sys.exit(f'[analyzer] story.json not found: {p}')
    return p

def load_history_stories(history_dir, exclude_path=None):
    stories = []
    if not history_dir or not os.path.isdir(history_dir):
        return stories
    for root, _, files in os.walk(history_dir):
        for fn in files:
            if fn == 'story.json':
                fp = os.path.abspath(os.path.join(root, fn))
                if exclude_path and fp == os.path.abspath(exclude_path):
                    continue
                try:
                    stories.append(json.load(open(fp, encoding='utf-8')))
                except Exception:
                    pass
    return stories[-20:]

def analyze_story(story, fix=False, history=None):
    st = copy.deepcopy(story)
    history = history or []
    issues = []
    fixes_applied = []
    score = 100

    # 1. Resolution & FPS
    w, h = st.get('width'), st.get('height')
    if w != 1080 or h != 1920:
        issues.append(f'Resolution is {w or 720}x{h or 1280} (below 1080x1920 Full HD standard).')
        score -= 10
        if fix:
            st['width'], st['height'] = 1080, 1920
            fixes_applied.append('Upgraded resolution to 1080x1920 Full HD')
    if st.get('fps', 30) < 30:
        issues.append(f'FPS is {st.get("fps")} (< 30fps).')
        score -= 5
        if fix:
            st['fps'] = 30
            fixes_applied.append('Standardized fps to 30')

    # 2. Style, Caption Theme & Shorts UI Safe Zone
    style = st.setdefault('style', {})
    cap = style.setdefault('caption', {})
    theme = cap.get('theme', 'classic' if cap.get('highlight') == '#ffdc1f' else 'pill')
    legacy_yellow = (theme == 'classic' or str(cap.get('highlight', '')).lower() == '#ffdc1f')
    if theme not in VALID_THEMES:
        issues.append(f'Unknown caption theme "{theme}" (valid: {sorted(VALID_THEMES)}).')
        score -= 8
        if fix:
            cap['theme'] = 'pill'
            theme = 'pill'
            fixes_applied.append('Reset invalid caption theme to "pill"')
    elif legacy_yellow:
        issues.append('Using legacy YouTuber yellow caption template (#ffdc1f / classic) — high Reused Content risk.')
        score -= 15
        if fix:
            cap['theme'] = 'pill'
            cap.pop('highlight', None)
            theme = 'pill'
            legacy_yellow = False
            fixes_applied.append('Switched caption theme from legacy yellow to BloxCine "pill"')

    cap_y = cap.get('y', 0.69)
    if cap_y < 0.56 or cap_y > 0.76:
        issues.append(f'Caption y={cap_y} is outside YouTube Shorts UI safe zone (0.58–0.75).')
        score -= 8
        if fix:
            cap['y'] = round(max(0.58, min(0.74, cap_y)), 3)
            fixes_applied.append(f'Clamped caption y to safe zone ({cap["y"]})')

    if not style.get('grain'):
        issues.append('Film grain overlay disabled — subtle film grain increases visual uniqueness.')
        score -= 4
        if fix:
            style['grain'] = 0.04
            fixes_applied.append('Enabled subtle film grain (0.04)')

    if not style.get('watermark') or style.get('watermark') in ('@ThePancham', '@YourChannel', '@BloxCineStudio'):
        issues.append(f'Watermark is "{style.get("watermark")}" — standardizing to @BloxTwistStories.')
        score -= 3
        if fix:
            style['watermark'] = '@BloxTwistStories'
            fixes_applied.append('Standardized watermark to @BloxTwistStories')

    # 3. Cast & Presets
    cast = st.get('cast', {})
    v4_preset_used = False
    for cname, cspec in cast.items():
        if isinstance(cspec, dict):
            pr = cspec.get('preset')
            if pr and pr not in VALID_PRESETS:
                issues.append(f'Cast "{cname}" uses unknown preset "{pr}".')
                score -= 6
            if pr in V4_PRESETS:
                v4_preset_used = True
            ex = cspec.get('expr')
            if ex and ex not in VALID_EXPRESSIONS:
                mapped = EXPR_ALIASES.get(str(ex).lower(), 'cold')
                issues.append(f'Cast "{cname}" uses unknown expression "{ex}" -> mapped to "{mapped}".')
                score -= 4
                if fix:
                    cspec['expr'] = mapped
                    fixes_applied.append(f'Mapped cast "{cname}" expression "{ex}" -> "{mapped}"')

    # 4. Shots, Phase-2 3-Second Punch-In Rule, Kallaway Hook & Rehook
    shots = st.get('shots', [])
    if not shots:
        issues.append('Story has 0 shots.')
        return {'score': 0, 'grade': 'F', 'monetization_safe': False, 'five_question_audit': {}, 'issues': issues, 'fixes': fixes_applied, 'stats': {}, 'story': st}

    speed = float(st.get('speed', 1.0))
    total_dur = 0.0
    v4_set_used = False
    v4_mood_used = False
    used_sets, used_moods = set(), set()
    static_long_shots = 0
    shot_durs = []
    has_rehook = False

    for si, sh in enumerate(shots):
        s_name = sh.get('set', '')
        used_sets.add(s_name)
        if s_name not in VALID_SETS:
            issues.append(f'Shot {si + 1}: unknown set "{s_name}".')
            score -= 6
        if s_name in V4_SETS:
            v4_set_used = True

        mood = sh.get('mood', 'day')
        used_moods.add(mood)
        if mood not in VALID_MOODS:
            issues.append(f'Shot {si + 1}: unknown mood "{mood}".')
            score -= 5
        if mood in V4_MOODS:
            v4_mood_used = True

        lines = sh.get('lines', [])
        sh_dur = sum((l.get('dur') if isinstance(l, dict) and l.get('dur') else est_line(l.get('text', '') if isinstance(l, dict) else l, speed)) for l in lines)
        sh_dur += sh.get('hold', 0) if lines else sh.get('dur', 1.0)
        shot_durs.append(sh_dur)
        total_dur += sh_dur

        cam = sh.get('camera', {})
        has_motion = bool(cam.get('move') or cam.get('whip') or cam.get('crash') or sh.get('fx'))
        # Phase 2: 3-Second Visual Punch-In Rule
        if sh_dur > 3.0 and not has_motion:
            static_long_shots += 1
            issues.append(f'Phase-2 3s Rule: Shot {si + 1} is {sh_dur:.1f}s without camera move or FX.')
            score -= 5
            if fix:
                sh.setdefault('camera', {})['move'] = 'push'
                fixes_applied.append(f'Added dynamic "push" camera punch-in to Shot {si + 1} (3s rule)')

        # Mid-video Rehook detection (40%–70% of shots)
        if len(shots) >= 4 and (0.3 * len(shots) <= si <= 0.75 * len(shots)):
            if sh.get('beat') in ('rehook', 'twist') or sh.get('in') in ('glitch', 'whip', 'flash', 'zoom') or (si > 0 and mood != shots[si - 1].get('mood', 'day')):
                has_rehook = True

        if isinstance(cam, dict) and cam.get('move') in MOVE_ALIASES:
            old_m = cam['move']
            new_m = MOVE_ALIASES[old_m]
            issues.append(f'Shot {si + 1}: camera move "{old_m}" -> mapped to "{new_m}".')
            if fix:
                cam['move'] = new_m
                fixes_applied.append(f'Shot {si + 1}: mapped camera move "{old_m}" -> "{new_m}"')
        for aname, aspec in (sh.get('cast') or {}).items():
            if isinstance(aspec, dict):
                ex = aspec.get('expr')
                if ex and ex not in VALID_EXPRESSIONS:
                    mapped = EXPR_ALIASES.get(str(ex).lower(), 'cold')
                    issues.append(f'Shot {si + 1} actor "{aname}": unknown expression "{ex}" -> mapped to "{mapped}".')
                    score -= 3
                    if fix:
                        aspec['expr'] = mapped
                        fixes_applied.append(f'Shot {si + 1} "{aname}": mapped expression "{ex}" -> "{mapped}"')
                for act in (aspec.get('do') or []):
                    if isinstance(act, dict) and act.get('do') in ACTION_ALIASES:
                        oa = act['do']; na = ACTION_ALIASES[oa]
                        if fix:
                            act['do'] = na
                            fixes_applied.append(f'Shot {si + 1} "{aname}": mapped action "{oa}" -> "{na}"')

    # Kallaway Hook check (Shot 1)
    s0 = shots[0]
    if not s0.get('lines') and not s0.get('fx'):
        issues.append('Kallaway Hook missing: Shot 1 needs a 0–2.5s spoken hook or visual FX.')
        score -= 8

    # Kallaway Mid-Video Rehook check
    if total_dur >= 20 and not has_rehook:
        issues.append('Kallaway Rehook missing: Stories >= 20s need a mid-video mood shift, glitch/whip cut, or twist beat.')
        score -= 6

    # Kallaway Ending CTA / Seamless Loop check
    last_sh = shots[-1]
    has_cta_or_loop = bool(last_sh.get('loop') or last_sh.get('beat') in ('cta', 'loop', 'payoff') or any(f.get('title') for f in last_sh.get('fx', [])) or any('?' in plain(l.get('text', '') if isinstance(l, dict) else l) for l in last_sh.get('lines', [])))
    if not has_cta_or_loop:
        issues.append('Kallaway Ending: Add a direct 1-line CTA question, banner title, or seamless loop cue on the final shot.')
        score -= 4

    # 5. Voiceover Psychology & 2026 Shorts Search SEO Check
    voice_profile = st.get('voice_profile')
    if not voice_profile:
        issues.append('Q5 Unique Voice: Set "voice_profile" (e.g., your channel\'s unique voice ID) in story.json.')
        score -= 4
        if fix:
            st['voice_profile'] = 'channel-unique-narrator'
            fixes_applied.append('Added "voice_profile" field (customize with your unique channel voice)')

    seo = st.get('seo') or {}
    if seo.get('title') and seo['title'].isupper() and len(seo['title']) > 12:
        issues.append('2026 Anti-Clickbait Guard: seo.title is ALL-CAPS — use natural Title Case with search keywords.')
        score -= 4
        if fix:
            st['seo']['title'] = seo['title'].title()
            fixes_applied.append('Converted ALL-CAPS seo.title to clean Title Case')

    # 6. Originality & 5-Question ("All 5 = NO") Audit
    if not v4_set_used and not v4_mood_used and not v4_preset_used:
        issues.append('Story uses only legacy v3 sets, moods, and presets — mix in BloxCine v4 assets for visual originality.')
        score -= 12

    # History repetition check (if --history provided)
    hist_same_theme = sum(1 for hst in history if hst.get('style', {}).get('caption', {}).get('theme') == theme)
    hist_same_set = sum(1 for hst in history if hst.get('shots') and hst['shots'][0].get('set') == shots[0].get('set'))

    q1_same_structure = (len(shots) < 3 or (not v4_set_used and not v4_mood_used and not v4_preset_used))
    q2_identical_layout = legacy_yellow or (len(history) >= 5 and hist_same_theme == len(history))
    q3_identical_visuals = (len(used_sets) == 1 and not v4_set_used) or (len(history) >= 5 and hist_same_set == len(history))
    q4_identical_mood = (len(used_moods) == 1 and not v4_mood_used)
    q5_shared_voice_sfx = (not bool(st.get('voice_profile')))

    five_q = {
        'Q1_same_structure_names_only': 'YES (RISK)' if q1_same_structure else 'NO (SAFE)',
        'Q2_identical_caption_layout_last_20': 'YES (RISK)' if q2_identical_layout else 'NO (SAFE)',
        'Q3_identical_sets_characters': 'YES (RISK)' if q3_identical_visuals else 'NO (SAFE)',
        'Q4_identical_mood_color_grade': 'YES (RISK)' if q4_identical_mood else 'NO (SAFE)',
        'Q5_shared_voice_or_fixed_sfx': 'YES (RISK)' if q5_shared_voice_sfx else 'NO (SAFE)',
    }
    all_five_no = all(v.startswith('NO') for v in five_q.values())

    if total_dur < 12:
        issues.append(f'Total estimated duration is short ({total_dur:.1f}s); 20–55s is optimal for US Shorts.')
        score -= 5
    elif total_dur > 62:
        issues.append(f'Total estimated duration is {total_dur:.1f}s (> 60s Shorts ceiling).')
        score -= 6

    score = max(0, min(100, score))
    grade = 'A+' if score >= 92 else 'A' if score >= 85 else 'B' if score >= 75 else 'C' if score >= 60 else 'D'

    return {
        'score': score,
        'grade': grade,
        'monetization_safe': score >= 80 and all_five_no,
        'all_five_no': all_five_no,
        'five_question_audit': five_q,
        'issues': issues,
        'fixes': fixes_applied,
        'stats': {
            'shots': len(shots),
            'estimated_duration_s': round(total_dur, 2),
            'resolution': f'{st.get("width", 1080)}x{st.get("height", 1920)}',
            'caption_theme': st.get('style', {}).get('caption', {}).get('theme', 'pill'),
            'v4_assets_used': {'sets': v4_set_used, 'moods': v4_mood_used, 'presets': v4_preset_used},
            'has_rehook': has_rehook,
            'has_cta_or_loop': has_cta_or_loop,
            'static_long_shots': static_long_shots,
        },
        'story': st,
    }

def main():
    ap = argparse.ArgumentParser(description='BloxCine Pro Studio v4.1 — Master Story Analyzer & All-5-NO Auditor')
    ap.add_argument('target', help='Project directory or path to story.json')
    ap.add_argument('--fix', action='store_true', help='Auto-standardize story.json in place')
    ap.add_argument('--history', default=None, help='Optional parent projects folder to check last 20 videos for repetition')
    ap.add_argument('--json', action='store_true', help='Output JSON report')
    args = ap.parse_args()

    path = resolve_story_path(args.target)
    with open(path, 'r', encoding='utf-8') as f:
        story = json.load(f)
    hist = load_history_stories(args.history, exclude_path=path)

    res = analyze_story(story, fix=args.fix, history=hist)
    if args.fix and res['fixes']:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(res['story'], f, indent=2)
        res_after = analyze_story(res['story'], fix=False, history=hist)
        res['score_before'] = res['score']
        res['score'] = res_after['score']
        res['grade'] = res_after['grade']
        res['monetization_safe'] = res_after['monetization_safe']
        res['all_five_no'] = res_after['all_five_no']
        res['five_question_audit'] = res_after['five_question_audit']
        res['remaining_issues'] = res_after['issues']

    if args.json:
        out = {k: v for k, v in res.items() if k != 'story'}
        print(json.dumps(out, indent=2))
        return

    print('================================================================')
    print('  BloxCine Pro Studio v4.1 — Master Creator & Monetization Audit')
    print('================================================================')
    print(f'File:       {path}')
    print(f'Resolution: {res["stats"].get("resolution")}  |  Shots: {res["stats"].get("shots")}  |  Est. Duration: {res["stats"].get("estimated_duration_s")}s')
    print(f'Caption:    {res["stats"].get("caption_theme")}  |  Rehook: {res["stats"].get("has_rehook")}  |  CTA/Loop: {res["stats"].get("has_cta_or_loop")}')
    if 'score_before' in res:
        print(f'Score:      {res["score_before"]}/100 -> {res["score"]}/100  (Grade: {res["grade"]})')
    else:
        print(f'Score:      {res["score"]}/100  (Grade: {res["grade"]})')
    print(f'All 5 = NO: {"PASS (ALL 5 = NO)" if res["all_five_no"] else "FAIL (Check Q1-Q5 below)"}')
    print(f'Status:     {"MONETIZATION-SAFE" if res["monetization_safe"] else "NEEDS UPGRADE (run with --fix)"}')
    print('\n5-Question Monetization-Safe Checklist:')
    for qk, qv in res['five_question_audit'].items():
        print(f'  {qk}: {qv}')
    if res['fixes']:
        print('\nAuto-Fixes Applied:')
        for fx in res['fixes']:
            print(f'  [+] {fx}')
    shown_issues = res.get('remaining_issues', res['issues'])
    if shown_issues:
        print('\nFindings / Recommendations:')
        for iss in shown_issues:
            print(f'  - {iss}')
    else:
        print('\nZero issues detected. Ready for Full HD render!')

if __name__ == '__main__':
    main()

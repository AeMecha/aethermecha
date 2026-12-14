"""Create local animation, audio, camera and prop tracks from the rehearsal score."""

import sys, gzip, os
from pathlib import Path

home = Path(__file__).resolve().parent
sys.path[:0] = [str(home), str(home.parent / "Contacts")]
import salvage
from proportions import axis_scale, section
from workshop import *
import workshop
from blocking import parts, cues, shots, hero

source_map = G
G = c.G = workshop.G = G0 + "/Meridian"
raw = c.RAW = c.RAW.parent / "Meridian"
b.E.make_directory(G) if not b.E.does_directory_exist(G) else None


exec(compile((home / "dress.py").read_text(), "dress.py", "exec"))


def curve(control, a, name, values):
    ident = u.AnimationCurveIdentifier()
    ident.set_curve_identifier(name, u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(a, name, u.RawCurveTrackTypes.RCT_FLOAT):
        assert control.add_curve(ident, 4, False)
    data = [
        u.RichCurveKey(
            time=f / 24, value=x, interp_mode=u.RichCurveInterpMode.RCIM_LINEAR
        )
        for f, x in enumerate(values)
    ]
    control.set_curve_keys(ident, data, False)


def actor_animation(part, name, actor, binding, score, stop):
    sk = actor.skeletal_mesh_component
    fac = u.AnimSequenceFactory()
    fac.target_skeleton = sk.skeletal_mesh_asset.skeleton
    anim = b.asset(G, "A_" + name + "_" + part, u.AnimSequence, lambda: fac)
    ctrl = anim.controller
    ctrl.open_bracket("Transfer Six / " + part, False)
    try:
        ctrl.remove_all_bone_tracks(False)
        ctrl.set_frame_rate(u.FrameRate(120, 1), False)
        ctrl.set_number_of_frames(u.FrameNumber(120), False)
        ctrl.set_frame_rate(u.FrameRate(24, 1), False)
        ctrl.set_number_of_frames(u.FrameNumber(stop), False)
        for bone, v in score["bones"].items():
            ctrl.add_bone_curve(bone, False)
            assert ctrl.set_bone_track_keys(
                bone,
                [V(*x[:3]) for x in v],
                [u.Quat(*x[3:]) for x in v],
                [V(section(bone)[0], axis_scale(bone), section(bone)[1])] * len(v),
                False,
            ), bone
        shapes = list(map(str, sk.skeletal_mesh_asset.get_all_morph_target_names()))
        for k, v in score["curves"].items():
            curve(ctrl, anim, next(x for x in shapes if x.endswith("Fcl_" + k)), v)
    finally:
        ctrl.close_bracket(False)
    b.save(anim)
    sk.set_animation(anim)
    s = binding.add_track(u.MovieSceneSkeletalAnimationTrack).add_section()
    s.set_range(0, stop)
    p = s.params
    p.animation = anim
    s.params = p
    print("TAKE", name, anim.get_play_length())


def audio(seq, name, start, gain):
    dest = "SW_" + name
    if not b.E.does_asset_exist(G + "/" + dest):
        req = u.AssetImportTask()
        req.filename = str(home / "Sound" / (name + ".wav"))
        req.destination_name = dest
        req.destination_path = G
        req.automated = req.save = True
        b.TOOLS.import_asset_tasks([req])
    sound = load(G + "/" + dest)
    sound.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
    sound.set_editor_property(
        "loading_behavior", u.SoundWaveLoadingBehavior.FORCE_INLINE
    )
    b.save(sound)
    tr = seq.add_track(u.MovieSceneAudioTrack)
    tr.set_display_name(name)
    s = tr.add_section()
    s.set_sound(sound)
    s.set_range(start, start + math.ceil(sound.duration * 24 - 0.0001))
    if gain != 1:
        s.get_all_channels()[0].set_default(gain)


def move(k, actor, name, data, vis, stop, times):
    if len(data) == stop + 1:
        times = range(stop + 1)
    assert len(times) == len(data)
    actor.set_actor_location_and_rotation(
        V(*data[0][:3]),
        R(roll=data[0][3], pitch=data[0][4], yaw=data[0][5]),
        False,
        True,
    )
    if len(data[0]) == 9:
        actor.set_actor_scale3d(V(*data[0][6:]))
    if any(x != data[0] for x in data):
        sec = k.add_track(u.MovieScene3DTransformTrack).add_section()
        sec.set_range(-4, stop + 3)
        for j, ch in enumerate(sec.get_all_channels()):
            vs = [x[j] if j < len(x) else 1.0 for x in data]
            ch.set_default(vs[0])
            if len(set(vs)) == 1:
                continue
            for f, (time, val) in enumerate(zip(times, vs)):
                if 0 < f < len(vs) - 1 and vs[f - 1] == val == vs[f + 1]:
                    continue
                jump = f + 1 < len(vs) and (
                    abs(vs[f + 1] - val) > 59
                    or name.startswith("Fan ")
                    and time < 55 <= times[f + 1]
                )
                interp = (
                    u.MovieSceneKeyInterpolation.CONSTANT
                    if jump
                    else u.MovieSceneKeyInterpolation.LINEAR
                )
                ch.add_key(
                    u.FrameNumber(int(time)),
                    val,
                    float(time - int(time)),
                    interpolation=interp,
                )
    if name in vis:
        values = vis[name]
        actor.set_actor_hidden_in_game(not values[0][1])
        s = k.add_track(u.MovieSceneVisibilityTrack).add_section()
        s.set_range(-4, stop + 3)
        ch = s.get_all_channels()[0]
        ch.set_default(values[0][1])
        for f, v in values:
            ch.add_key(u.FrameNumber(f), v)


def create(part):
    check = part in ("Previous", "Dream", "Neutral")
    wide=part.startswith("Whole")
    study=part.startswith("Study") or wide
    original=(part[5:] or "Workshop") if study else part
    if study: shots[part]=shots[original]
    if wide:
        from blocking import rehearse
        shots[part]=rehearse[original]
    stop=4 if check else parts[original]
    seq, actors = c.clone(source_map, "Contacts", "Contacts", part)
    hair = actors["Jay full hair"].get_component_by_class(u.GroomComponent)
    settings = hair.get_editor_property("simulation_settings")
    settings.set_editor_property("override_settings", True)
    solver = settings.get_editor_property("solver_settings")
    solver.set_editor_property("enable_simulation", False)
    settings.set_editor_property("solver_settings", solver)
    hair.set_editor_property("simulation_settings", settings)
    # A head turn beats an indoor draft. Never let transient dynamics strip the fringe.
    for track in list(seq.get_tracks()):
        seq.remove_track(track)
    for k in list(seq.get_bindings()):
        k.remove()
    for actor in actors.values():
        if isinstance(actor, u.CineCameraActor):
            A.destroy_actor(actor)
    dress(actors, original if wide else part)
    if wide:
        for a in A.get_all_level_actors():
            if isinstance(a,u.Light): a.light_component.set_intensity(0)
        for j,(x,y) in enumerate([(244,0),(133,136),(-118,224),(-177,-146),(0,375),(33,-64)]):
            light("Softbox"+str(j),(x-107,y+52,206),(x,y,86),(.94,.94,.94),42,148,128,310)
            light("Wall bounce "+str(j),(x+117,y-37,170),(x,y,73),(.92,.92,.92),19,113,112,290)
    seq.set_playback_start(0)
    seq.set_playback_end(stop)
    seq.set_view_range_end(stop / 24)
    seq.set_work_range_end(stop / 24)
    with gzip.open(raw / (("Workshop" if check else original) + ".json.gz"), "rt") as f:
        take = json.load(f)
    for name, data in take["objects"].items():
        if check and name != "Jay":
            continue
        if check:
            data = data[:5]
        actor = actors[name]
        k = seq.add_possessable(actor)
        if name in take["characters"]:
            actor_animation(
                part, name, actor, k, take["characters"][name], 888 if check else stop
            )
        move(k, actor, name, data, take["visibility"], stop, take["times"])
    if original == "Workshop":
        for ch in screens + ["Bench","BenchIdle"]:
            actor = actors[ch]
            k = seq.add_possessable(actor)
            values = take["visibility"][ch]
            actor.set_actor_hidden_in_game(not values[0][1])
            s = k.add_track(u.MovieSceneVisibilityTrack).add_section()
            s.set_range(-4, stop + 3)
            v = s.get_all_channels()[0]
            v.set_default(values[0][1])
            for f, x in values:
                v.add_key(u.FrameNumber(f), x)
    for cue in [] if check or study else cues(part):
        audio(seq, *cue)
    trk = seq.add_track(u.MovieSceneCameraCutTrack)
    gates = [round(x[0] * 24) for x in shots[part]] + [stop]
    for i, (_, p, target, mm) in enumerate(shots[part]):
        lens = make_camera(seq, part + " %02d" % (i + 1), p, target, mm, 6.3)
        cut(seq, trk, lens, gates[i], gates[i + 1])
    c.save(seq)
    if study:
        print("HOME_READY",part,len(seq.get_bindings()))
        return
    for job, w, samp in [
        (part + "Test", 960 if check else 640, 6 if check else 1),
        (part + "Review", 1280, 3),
        (part + "Path", 1920, 26),
    ]:
        if check and not job.endswith("Test"):
            continue
        begin = hero[part] if job.endswith("Path") else 0
        c.settings(part, job, begin, begin + 1 if begin else stop, w, samp)
        cfg = load(G + "/MRQ_" + job)
        cfg.find_setting_by_class(
            u.MoviePipelineOutputSetting
        ).output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/Meridian/" + job
        )
        cfg.find_or_add_setting_by_class(
            u.MoviePipelineCameraSetting
        ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
        b.save(cfg)
    print("HOME_READY", part, len(seq.get_bindings()))


for part in os.environ.get("TAKES", " ".join(parts)).split():
    create(part)

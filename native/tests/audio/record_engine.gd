extends SceneTree
## Records engines and faults through Godot's own mixer, for art/audio/listen.py to measure. Real time: about seven seconds a case.
##   bash native/tools/gd.sh --headless -s res://tests/audio/record_engine.gd -- <folder> [case ...]
## A case is <layout>:<fault,fault>:<what>. what: idle, start, rev, drive.

const CASES := ["i4::idle", "i4:bigEnd:idle", "i4:tappets:idle", "i4:manifold,blowing:idle", "i4:belt:idle", "i4:waterPump,tick:idle", "i4:plugs:idle", "i4:burntValve:idle", "i4:vacuumLeak:idle", "i4:exhaust:idle", "i4:heatShield:idle",
	"i4::start", "i4:battery:start", "i4:starter:start", "i2::start", "v8::start", "i4::rev", "i4:bigEnd:rev", "i4:heatShield:rev", "i4:belt:rev", "i2::rev", "i6::rev", "v8::rev",
	"i4::drive", "i4:bearing:drive", "i4:tires,hum:drive", "i4:discs:drive", "i4:bushes:drive", "i4:synchro:drive"]

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		print("Where to?")
		quit(1)
		return
	AudioBuses.ensure()
	var rec := AudioEffectRecord.new()
	rec.format = AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Engines"), rec)
	var world := Node3D.new()
	root.add_child(world)
	var cam := Camera3D.new() # a person standing by the front wing with the hood up
	world.add_child(cam)
	cam.look_at_from_position(Vector3(-1.6, 1.6, -1.6), Vector3(0, 0.6, 0))
	cam.make_current()
	var cost := 0
	var frames := 0
	for c: String in args.slice(1) if args.size() > 1 else PackedStringArray(CASES):
		var part := c.split(":")
		var v := EngineVoice.new()
		v.layout = part[0]
		v.faults.assign(Array(part[1].split(",", false)))
		world.add_child(v)
		await process_frame
		if part[2] == "start":
			rec.set_recording_active(true)
		v.start()
		if part[2] != "start":
			await v.caught
			await create_timer(2.2 if part[2] != "drive" else 1.4).timeout
			rec.set_recording_active(true)
		var t := 0.0
		var did := {}
		var span: float = {"idle": 4.0, "start": 6.0, "rev": 5.0, "drive": 7.0}[part[2]]
		var last := Time.get_ticks_usec()
		while t < span:
			await process_frame
			var now := Time.get_ticks_usec()
			t += (now - last) / 1e6
			last = now
			if part[2] == "rev" and t > 0.6 and not did.has("a"):
				did.a = true
				v.rev(4200.0, 1.2)
			if part[2] == "start" and t > 5.0 and not did.has("b"):
				did.b = true
				v.turn_off()
			if part[2] == "drive":
				v.wheel_speed = clampf(t * 6.0, 0.0, 16.0) if t < 5.0 else maxf(0.0, 16.0 - (t - 5.0) * 9.0)
				v.brake = 0.8 if t > 5.0 else 0.0
				v.rpm = (1200.0 + 2600.0 * fmod(t, 1.7) / 1.7) if t < 5.0 else 1100.0
				v.load = 0.7 if t < 5.0 else 0.0
				if t > 1.65 and not did.has("c"):
					did.c = true
					v.shift()
				if t > 3.0 and not did.has("d"):
					did.d = true
					v.bump(1.0)
		rec.set_recording_active(false)
		var a := Time.get_ticks_usec()
		for i in 200:
			v._now = 900.0 + i * 20.0 # the worst case: the revs never rest
			v._mix()
		cost += Time.get_ticks_usec() - a
		frames += 200
		var w := rec.get_recording()
		w.save_to_wav("%s/%s.wav" % [args[0], c.replace(":", "_").replace(",", "+")])
		v.queue_free()
		await process_frame
	print("mix costs %.0f microseconds a frame" % (float(cost) / maxi(frames, 1)))
	quit()

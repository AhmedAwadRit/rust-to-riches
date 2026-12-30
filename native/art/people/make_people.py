"""Makes the people of cast.py: body, face, clothes and poses.

  python native/art/people/make_people.py [id ...]      without names: everybody
  bash native/tools/gd.sh --headless -s res://people/person_pack.gd -- <this folder>/out [id ...]
"""
import json, os, sys, time
import cast, person_build as B, person_pose as P

RAW = "native/art/people/out"  # what person_pack.gd turns into the game's own files; not kept

if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    json.dump(dict(who=cast.NAMES, kin=cast.KIN, crowd=cast.CROWD), open("native/assets/people/cast.json", "w"), indent=1)
    for n in sys.argv[1:] or list(cast.CAST):
        t = time.time(); r = cast.CAST[n]; r = dict(r, shoes="shoes02") if r["shoes"] == "sneaker" else r; b = B.build(r); k = B.write(b, f"{RAW}/{n}.glb"); poses = P.solve(b)
        json.dump(dict(names=B.NAMES, parents=[p for _, p, _ in b["bones"]], rest=[round(float(x), 6) for _, _, m in b["bones"] for x in m[:3, :4].reshape(-1)], look=cast.look(cast.CAST[n]), poses=poses), open(f"{RAW}/{n}.json", "w"))
        print(n, k, "triangles,", round(os.path.getsize(f"{RAW}/{n}.glb") / 1e6, 1), "MB raw,", round(time.time() - t), "s", flush=True)

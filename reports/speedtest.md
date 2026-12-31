# Speed test (GitHub-hosted runner)

- Linux-7.0.0-1020-azure-x86_64-with-glibc2.39, 4 CPU, node v22.23.5
- doctor exit 0 
- film used: a packaged film (declared duration 4 s, 1 candidates)
- gate exit 0
- 960x540@30: 120 frames, 4.00 s film in 54 s = 13.4 s per film second
- 1920x1080@30: 120 frames, 4.00 s film in 213 s = 53.3 s per film second
- slicing: 60 + 60 frames joined = 120, full = 120, worst-frame PSNR joined vs full = 43.298244 dB
- --jobs 2 at 540p30: 13.5 s per film second
- --jobs 4 at 540p30: 13.4 s per film second

10-minute film at 1080p30 on one job: 8.9 h. In 20 parallel slices: about 27 min plus setup.

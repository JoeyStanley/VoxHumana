### Accepted formats

WAV, MP3, FLAC, M4A, OGG, and AIFF. WAV is best because it is uncompressed and usually returns 
the best results. MP3, M4A, and OGG files are converted to WAV when you upload them, because some of
the tools VoxHumana uses can't read those formats correctly. (The Praat that measures formants reads
MP3 files a few hundredths of a second late, which would shift every vowel measurement.) AAC files
need to be saved as M4A (or WAV) first.

### File size

Maximum upload is 1 GB. A 60-minute WAV at 44.1 kHz stereo is about 600 MB. If you have
a larger file, you'll need to manually split the recording into segments, run each 
one separately, and then combine the output CSVs. Here are some instructions on how to 
do the splitting.

Using Audacity: 

1. Zoom in to where you want the split to happen and click on a period of silence.
1. Click Edit → Audio Clips → Split
1. Highlight the first half, save it, and run it through VoxHumana.
1. Repeat for the second half.   

Using Praat: [TODO]

It is recommended that you do these splits manually, rather than programatically (i.e.
using a script to cut the file in half) so that you can ensure a split doesn't happen in 
the middle of a word.

### Audio quality tips

16 kHz or higher sample rate is recommended. Mono and stereo both work. VoxHumana mixes the
channels of a stereo file together, so every step hears everything on either channel. If the
speaker and interviewer are on separate channels, both of them get transcribed, aligned, and
measured; to keep just the speaker, export their channel as a mono file and upload that. If the
two channels cancel each other out when mixed (one channel's polarity is inverted), VoxHumana
will say so when you submit.

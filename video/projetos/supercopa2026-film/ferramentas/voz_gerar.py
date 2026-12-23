import torch,soundfile as sf,sys,time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.bfloat16)
I=["Voz masculina muito grave, de baixo profundo, encorpada, de locutor de trailer de cinema. Homem brasileiro de 45 anos. Fala rápido, com firmeza, impacto e empolgação crescente, sempre no registro grave, sem gritar.",
"A deep, low-pitched bass male voice, 45-year-old Brazilian movie-trailer announcer. Low fundamental pitch throughout, resonant chest tone, close to the microphone. Fast tempo, confident, intense, thrilling, with punchy stresses and dynamic intonation. Never shouting.",
"Male, very deep voice. Brazilian sports TV promo voice-over: quick pace, energetic, electrifying, gripping, resonant and low."]
T="Ele fez o gol, mas a taça foi do Al Ahli. De um lado, Ivan Tôuni, o artilheiro! Do outro, ele: Cristiano Ronaldo! Novecentos e noventa e um gols na carreira! Agora, é revanche! Frente a frente, dois gigantes, uma taça! Al Ahli e Al Nassr, a grande final da Supercopa Saudita! Dia vinte e três, uma da tarde, ao vivo, no Canal Gôuti!"

for s in (11,):
  torch.manual_seed(s);t=time.time()
  w,sr=m.generate_voice_design(text=[T]*3,instruct=I,language=["Portuguese"]*3,max_new_tokens=400)
  for k,x in enumerate(w): sf.write(f"voz/c{s}{k}.wav",x,sr);print(s,k,len(x)/sr,time.time()-t,flush=True)

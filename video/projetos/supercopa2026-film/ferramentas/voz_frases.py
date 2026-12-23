import torch,soundfile as sf,time
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16)
P=m.create_voice_clone_prompt(ref_audio="ref.wav",ref_text="De um lado, Ivan Tôuni, o artilheiro! Do outro, ele: Cristiano Ronaldo! Novecentos e noventa e um gols na carreira!")
T=["Agora, é revanche!","Agora... é revanche!!","Frente a frente! Dois gigantes! Uma taça!"]
for s in (3,4):
  torch.manual_seed(s);t=time.time()
  w,sr=m.generate_voice_clone(text=T,language=["Portuguese"]*3,voice_clone_prompt=P*3 if isinstance(P,list) else P,max_new_tokens=70)
  for k,x in enumerate(w): sf.write(f"voz/r{s}{k}.wav",x,sr)
  print(s,[len(x)/sr for x in w],time.time()-t,flush=True)
print('FIM',flush=True)

// node teste-linha2.js — regras da linha do tempo nova
const M = require("./linha2.js"), a = require("assert"), dur = () => 20, c = (x, y, vel = 1, f = 0) => ({ f, a: x, b: y, vel }), q = (n) => Math.round(n * 1e3) / 1e3;
const S = [c(0, 4), c(10, 14, 2), c(5, 8)]; // 4 s, 2 s, 3 s
a.deepEqual(M.inis(S), [0, 4, 6]); a.equal(M.total(S), 9);
a.deepEqual(M.corta(S, 5).map((x) => [x.a, x.b]), [[0, 4], [10, 12], [12, 14], [5, 8]]); a.equal(M.corta(S, 4.1).length, 3); // perto do corte: não divide
let t = M.tira({ clips: S, camadas: [{ id: 1, T0: 1, T1: 3.5 }, { id: 2, T0: 7, T1: 8 }, { id: 3, T0: 3.2, T1: 4.8 }], marcas: [{ t: 4 }, { t: 8 }] }, 3, 5);
a.equal(q(M.total(t.clips)), 7); a.deepEqual(t.camadas.map((x) => [x.id, x.T0, x.T1]), [[1, 1, 3], [2, 5, 6]]); a.deepEqual(t.marcas, [{ t: 6 }]);
a.deepEqual(M.insere(S, [c(1, 2)], 5).clips.length, 5); a.equal(M.insere(S, [c(1, 2)], 5).j, 2); a.equal(M.insere(S, [c(1, 2)], 9).j, 3); a.equal(M.insere(S, [c(1, 2)], 0).j, 0);
a.deepEqual(M.move(S, [0], 8.9).clips.map((x) => x.a), [10, 5, 0]); a.deepEqual(M.move(S, [2], 0).clips.map((x) => x.a), [5, 0, 10]); a.deepEqual(M.move(S, [0, 2], 5.5).clips.map((x) => x.a), [10, 0, 5]); a.equal(M.move(S, [0], 8.9, true).clips.length, 4);
a.equal(M.apara(S, 1, "l", 1, dur)[1].a, 12); a.equal(M.apara(S, 0, "l", -3, dur)[0].a, 0); a.equal(M.apara(S, 0, "r", 99, dur)[0].b, 20);
for (const d of [-9, -1, 1, 9]) { const r = M.rola(S, 0, d, dur); a.equal(q(M.total(r)), 9); a(r[0].b <= 20 && r[1].a >= 0 && M.len(r[0]) > 0.19 && M.len(r[1]) > 0.19); }
a.equal(M.estica(S, 0, 2)[0].vel, 2); a.equal(M.estica(S, 0, 0.1)[0].vel, 4); a.equal(M.estica(S, 0, 99)[0].vel, 0.25);
t = M.escorrega(S, 2, 99, dur)[2]; a.deepEqual([t.a, t.b], [0, 3]); t = M.escorrega(S, 2, -99, dur)[2]; a.deepEqual([t.a, t.b], [17, 20]);
a.deepEqual(M.faixas([{ T0: 0, T1: 4 }, { T0: 2, T1: 5 }, { T0: 6, T1: 7 }, { T0: 3, T1: 3.5 }]), [0, 1, 0, 2]);
console.log("ok");

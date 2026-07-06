import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.API_URL || "http://localhost:8000";

export const options = {
  stages: [
    { duration: "5s", target: 10 },
    { duration: "20s", target: 10 },
    { duration: "5s", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.01"], // menos de 1% de erro
    http_req_duration: ["p(95)<500"], // 95% das respostas abaixo de 500ms
  },
};

export default function () {
  const list = http.get(`${BASE_URL}/clientes`);
  check(list, { "GET /clientes -> 200": (r) => r.status === 200 });

  const payload = JSON.stringify({
    nome: `k6-load-${__VU}-${__ITER}`,
    endereco: "Rua de Carga, 1",
  });
  const created = http.post(`${BASE_URL}/clientes`, payload, {
    headers: { "Content-Type": "application/json" },
  });
  check(created, {
    "POST /clientes -> 2xx": (r) => r.status >= 200 && r.status < 300,
  });

  sleep(1);
}

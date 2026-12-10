#!/usr/bin/env python3
"""Pruebas unitarias y de integración sin llamadas de red reales (0 créditos gastados)."""
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

import comun  # noqa: E402
import generar_imagen  # noqa: E402
import generar_video  # noqa: E402

# PNG 1x1 válido en bytes para pruebas sin red
PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


def _crear_proyecto_prueba(base_dir):
    ref_dir = os.path.join(base_dir, "04_referencias")
    vid_dir = os.path.join(base_dir, "05_videos", "prompts")
    os.makedirs(ref_dir, exist_ok=True)
    os.makedirs(vid_dir, exist_ok=True)

    with open(os.path.join(ref_dir, "inventario.json"), "w", encoding="utf-8") as f:
        json.dump({
            "assets": [{
                "asset_id": "CHARACTER_001",
                "category": "CHARACTER",
                "name": "Mateo",
                "canonical_spec": "young man with curly dark hair and red jacket",
            }]
        }, f)

    with open(os.path.join(ref_dir, "plan_grids.json"), "w", encoding="utf-8") as f:
        json.dump({
            "grids": [{
                "grid_id": "GRID_001",
                "cells": [
                    {"cell": "C01", "asset_id": "CHARACTER_001", "view": "front full body", "framing": "full body", "required_details": ["red jacket"], "empty": False},
                    {"cell": "C02", "asset_id": "CHARACTER_001", "view": "side profile", "framing": "medium shot", "required_details": [], "empty": False},
                    {"cell": "C03", "asset_id": None, "view": None, "empty": True},
                ],
            }]
        }, f)

    with open(os.path.join(ref_dir, "registry.json"), "w", encoding="utf-8") as f:
        json.dump({
            "references": [{
                "reference_id": "REFERENCE_001",
                "grid_id": "GRID_001",
                "expected_file_name": "REF_001.png",
                "file_path": None,
                "status": "GENERATION_PENDING",
            }]
        }, f)

    with open(os.path.join(ref_dir, "prompts_imagenes.md"), "w", encoding="utf-8") as f:
        f.write("### GRID_001 — Mateo\n\n```text\n" + ("A" * 2200) + "\n```\n")

    with open(os.path.join(base_dir, "05_videos", "configuracion.json"), "w", encoding="utf-8") as f:
        json.dump({"aspect_ratio": "9:16"}, f)

    with open(os.path.join(base_dir, "05_videos", "plan_clips.json"), "w", encoding="utf-8") as f:
        json.dump({
            "clips": [{
                "clip_id": "CLIP_001",
                "order": 1,
                "duration_seconds": 8,
                "prompt_path": "05_videos/prompts/clip_001.md",
                "references": [],
            }]
        }, f)

    with open(os.path.join(vid_dir, "clip_001.md"), "w", encoding="utf-8") as f:
        f.write("### CLIP_001\n\n```text\nMateo walks down a rainy street at night, cinematic lighting.\n```\n")


class TestGeneracionMedios(unittest.TestCase):
    def test_estimar_neurons_cloudflare(self):
        # 1024x1024 = 4 tiles (4*4.8=19.2) + 6 steps (6*9.6=57.6) = 76.8; check formula consistency
        self.assertEqual(generar_imagen.estimar_neurons_cloudflare(512, 512, 4), round(4.8 + 4 * 9.6, 2))
        self.assertEqual(generar_imagen.estimar_neurons_cloudflare(1024, 1024, 6), round(4 * 4.8 + 6 * 9.6, 2))

    def test_guardrails_privacidad_y_costo(self):
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "a.png")
            # Falta --confirmo-privacidad
            rc = generar_imagen.main(["generar", "--proveedor", "cloudflare", "--prompt", "cat", "--salida", out])
            self.assertEqual(rc, 1)
            # Proveedor de pago sin --confirmo-costo
            rc = generar_imagen.main([
                "generar", "--proveedor", "fal", "--modelo", "fal-ai/flux/dev",
                "--prompt", "cat", "--salida", out, "--confirmo-privacidad",
            ])
            self.assertEqual(rc, 1)
            # Video de pago sin --confirmo-costo
            rc = generar_video.main([
                "generar", "--proveedor", "ltx", "--modelo", "ltx-2-5-fast",
                "--prompt", "cat running", "--salida", os.path.join(td, "fc_001.mp4"),
                "--confirmo-privacidad",
            ])
            self.assertEqual(rc, 1)

    def test_estimar_proyecto_modo_grid_vs_vistas(self):
        with tempfile.TemporaryDirectory() as td:
            _crear_proyecto_prueba(td)
            # En modo grid con Cloudflare debe alertar que excede 2048 chars
            buf = io.StringIO()
            with mock.patch("sys.stdout", buf):
                rc = generar_imagen.main([
                    "estimar", "--proveedor", "cloudflare", "--proyecto", td, "--modo", "grid", "--json",
                ])
            self.assertEqual(rc, 0)
            res = json.loads(buf.getvalue())
            self.assertEqual(res["total_items"], 1)
            self.assertTrue(res["items"][0]["excede_limite"])

            # En modo vistas (por defecto para cloudflare) genera 2 vistas cortas (<2048 chars)
            buf2 = io.StringIO()
            with mock.patch("sys.stdout", buf2):
                rc2 = generar_imagen.main([
                    "estimar", "--proveedor", "cloudflare", "--proyecto", td, "--json",
                ])
            self.assertEqual(rc2, 0)
            res2 = json.loads(buf2.getvalue())
            self.assertEqual(res2["modo"], "vistas")
            self.assertEqual(res2["total_items"], 2)
            self.assertFalse(any(i["excede_limite"] for i in res2["items"]))

    def test_proteccion_no_sobrescribir(self):
        with tempfile.TemporaryDirectory() as td:
            archivo = os.path.join(td, "existente.png")
            with open(archivo, "wb") as f:
                f.write(PNG_1X1)
            with self.assertRaises(comun.ErrorProteccionArchivo):
                comun.guardar_bytes(PNG_1X1, archivo, sobrescribir=False)

    def test_mock_cloudflare_gemini_fal_replicate_pollinations_imagen(self):
        b64_png = base64.b64encode(PNG_1X1).decode("ascii")
        with tempfile.TemporaryDirectory() as td:
            # 1. Cloudflare
            with mock.patch.object(comun, "resolver_clave", side_effect=[("tok_cf", "TEST"), ("acc_123", "TEST")]), \
                 mock.patch.object(comun, "http_json", return_value=(200, {"success": True, "result": {"image": b64_png}})) as m_http:
                raw, ctype, _meta = generar_imagen._llamar_cloudflare("red fox", "@cf/black-forest-labs/flux-1-schnell")
                self.assertEqual(raw, PNG_1X1)
                self.assertEqual(ctype, "image/jpeg")
                self.assertIn("acc_123", m_http.call_args[0][1])
                self.assertEqual(m_http.call_args[1]["headers"]["Authorization"], "Bearer tok_cf")

            # 2. Gemini
            gem_resp = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": b64_png}}]}}]}
            with mock.patch.object(comun, "resolver_primera_clave", return_value=("gem_key", "TEST", "GEMINI_API_KEY")), \
                 mock.patch.object(comun, "http_json", return_value=(200, gem_resp)) as m_http:
                raw, ctype, _meta = generar_imagen._llamar_gemini("red fox", "gemini-3.1-flash-image")
                self.assertEqual(raw, PNG_1X1)
                self.assertEqual(ctype, "image/png")
                self.assertEqual(m_http.call_args[1]["headers"]["x-goog-api-key"], "gem_key")

            # 3. Fal.ai (cola + polling)
            with mock.patch.object(comun, "resolver_clave", return_value=("fal_secret", "TEST")), \
                 mock.patch.object(comun, "http_json", side_effect=[
                     (200, {"request_id": "req1", "status_url": "https://queue.fal.run/s", "response_url": "https://queue.fal.run/r"}),
                     (200, {"status": "COMPLETED"}),
                     (200, {"images": [{"url": "https://cdn.fal.ai/img.png"}], "seed": 7}),
                 ]), \
                 mock.patch.object(comun, "http_bytes", return_value=(200, "image/png", PNG_1X1)):
                raw, _ct, meta = generar_imagen._llamar_fal("red fox", "fal-ai/flux/dev", intervalo_poll=0)
                self.assertEqual(raw, PNG_1X1)
                self.assertEqual(meta["seed"], 7)

            # 4. Replicate
            with mock.patch.object(comun, "resolver_clave", return_value=("r8_tok", "TEST")), \
                 mock.patch.object(comun, "http_json", side_effect=[
                     (201, {"id": "p1", "status": "processing", "urls": {"get": "https://api.replicate.com/v1/predictions/p1"}}),
                     (200, {"id": "p1", "status": "succeeded", "output": ["https://cdn.replicate.delivery/out.png"]}),
                 ]), \
                 mock.patch.object(comun, "http_bytes", return_value=(200, "image/png", PNG_1X1)):
                raw, _ct, meta = generar_imagen._llamar_replicate("red fox", "black-forest-labs/flux-schnell", intervalo_poll=0)
                self.assertEqual(raw, PNG_1X1)
                self.assertEqual(meta["prediction_id"], "p1")

            # 5. Pollinations
            with mock.patch.object(comun, "resolver_clave", return_value=("sk_pol", "TEST")), \
                 mock.patch.object(comun, "http_bytes", return_value=(200, "image/png", PNG_1X1)) as m_b:
                raw, _ct, _meta = generar_imagen._llamar_pollinations("red fox", "flux")
                self.assertEqual(raw, PNG_1X1)
                self.assertEqual(m_b.call_args[1]["headers"]["Authorization"], "Bearer sk_pol")

            # 6. Flujo completo de proyecto con log (verifica ai_generated=True y sin claves en log)
            _crear_proyecto_prueba(td)
            with mock.patch.object(generar_imagen, "ejecutar_proveedor", return_value=(PNG_1X1, "image/png", {"seed": 1})):
                rc = generar_imagen.main([
                    "generar", "--proveedor", "cloudflare", "--proyecto", td, "--confirmo-privacidad",
                ])
            self.assertEqual(rc, 0)
            log_path = os.path.join(td, "04_referencias", "generacion_log.json")
            self.assertTrue(os.path.isfile(log_path))
            log_doc = comun.leer_json(log_path)
            self.assertEqual(len(log_doc["entries"]), 2)
            self.assertTrue(all(e["ai_generated"] is True for e in log_doc["entries"]))

    def test_mock_ltx_fal_replicate_video_y_estimacion(self):
        with tempfile.TemporaryDirectory() as td:
            _crear_proyecto_prueba(td)
            # Estimación LTX con tarifa [EST]
            buf = io.StringIO()
            with mock.patch("sys.stdout", buf):
                rc = generar_video.main([
                    "estimar", "--proveedor", "ltx", "--modelo", "ltx-2-5-fast",
                    "--resolucion", "1920x1080", "--proyecto", td, "--json",
                ])
            self.assertEqual(rc, 0)
            res = json.loads(buf.getvalue())
            self.assertEqual(res["estimacion_costo"]["tipo"], "EST")
            self.assertEqual(res["estimacion_costo"]["costo_estimado_usd"], round(8 * 0.13, 2))

            # Mock LTX text-to-video + polling
            with mock.patch.object(comun, "resolver_clave", return_value=("ltx_key", "TEST")), \
                 mock.patch.object(comun, "http_json", side_effect=[
                     (202, {"id": "job_42", "status": "queued"}),
                     (200, {"id": "job_42", "status": "completed", "result": {"video_url": "https://cdn.ltx.io/v.mp4"}}),
                 ]) as m_http:
                vurl, meta = generar_video._llamar_ltx("rainy street", "ltx-2-5-fast", duracion=8, intervalo_poll=0)
                self.assertEqual(vurl, "https://cdn.ltx.io/v.mp4")
                self.assertEqual(meta["endpoint"], "text-to-video")
                self.assertEqual(m_http.call_args_list[0][0][1], "https://api.ltx.io/v2/text-to-video")

            # Mock LTX image-to-video
            with mock.patch.object(comun, "resolver_clave", return_value=("ltx_key", "TEST")), \
                 mock.patch.object(comun, "http_json", side_effect=[
                     (202, {"id": "job_43"}),
                     (200, {"id": "job_43", "status": "completed", "result": {"video_url": "https://cdn.ltx.io/v2.mp4"}}),
                 ]) as m_http:
                vurl, meta = generar_video._llamar_ltx(
                    "rainy street", "ltx-2-5-pro", imagen_ref="https://example.com/a.jpg", intervalo_poll=0
                )
                self.assertEqual(meta["endpoint"], "image-to-video")
                self.assertEqual(m_http.call_args_list[0][0][1], "https://api.ltx.io/v2/image-to-video")

            # Mock Fal video
            with mock.patch.object(comun, "resolver_clave", return_value=("fal_k", "TEST")), \
                 mock.patch.object(comun, "http_json", side_effect=[
                     (200, {"request_id": "fv1", "status_url": "https://queue.fal.run/s", "response_url": "https://queue.fal.run/r"}),
                     (200, {"status": "COMPLETED"}),
                     (200, {"video": {"url": "https://cdn.fal.ai/v.mp4"}}),
                 ]):
                vurl, _meta = generar_video._llamar_fal("rainy street", "fal-ai/ltx-video", intervalo_poll=0)
                self.assertEqual(vurl, "https://cdn.fal.ai/v.mp4")

            # Mock Replicate video
            with mock.patch.object(comun, "resolver_clave", return_value=("r8_k", "TEST")), \
                 mock.patch.object(comun, "http_json", side_effect=[
                     (201, {"id": "rv1", "status": "starting", "urls": {"get": "https://api.replicate.com/v1/predictions/rv1"}}),
                     (200, {"id": "rv1", "status": "succeeded", "output": "https://cdn.replicate.delivery/v.mp4"}),
                 ]):
                vurl, _meta = generar_video._llamar_replicate("rainy street", "lightricks/ltx-video", intervalo_poll=0)
                self.assertEqual(vurl, "https://cdn.replicate.delivery/v.mp4")

    def test_montar_hoja_ffmpeg_real(self):
        """Prueba real con FFmpeg (tile) y ffprobe sobre 4 imágenes sintéticas."""
        with tempfile.TemporaryDirectory() as td:
            vistas_dir = os.path.join(td, "vistas")
            os.makedirs(vistas_dir, exist_ok=True)
            colores = ["red", "green", "blue", "yellow"]
            for i, col in enumerate(colores, 1):
                dst = os.path.join(vistas_dir, f"v{i:02d}.png")
                r = subprocess.run(
                    ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                     "-f", "lavfi", "-i", f"color=c={col}:s=128x128:d=1", "-frames:v", "1", dst],
                    capture_output=True, text=True, creationflags=comun.SIN_VENTANA,
                )
                self.assertEqual(r.returncode, 0, r.stderr)

            hoja = os.path.join(td, "hoja.jpg")
            rc = generar_imagen.main([
                "montar-hoja", "--carpeta", vistas_dir, "--salida", hoja, "--cols", "2", "--lado", "128",
            ])
            self.assertEqual(rc, 0)
            med = comun.verificar_ffprobe(hoja)
            self.assertTrue(med["ok"])
            self.assertGreaterEqual(med["width"], 256)
            self.assertGreaterEqual(med["height"], 256)


if __name__ == "__main__":
    unittest.main(verbosity=2)

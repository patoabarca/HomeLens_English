-- HomeLens English: métricas de síntesis de voz. No ejecutar automáticamente.
-- Requiere previamente sql/migracion_tarea_consumo_ia.sql (creadores_autorizados).
BEGIN;

CREATE TABLE IF NOT EXISTS public.consumo_tts (
    operacion_id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    fecha TIMESTAMPTZ NOT NULL DEFAULT now(),
    voz TEXT NOT NULL,
    idioma TEXT NOT NULL,
    caracteres INTEGER NOT NULL CHECK (caracteres > 0),
    estado TEXT NOT NULL CHECK (estado IN ('EXITO', 'ERROR')),
    duracion_ms INTEGER NOT NULL CHECK (duracion_ms >= 0)
);
CREATE INDEX IF NOT EXISTS idx_consumo_tts_user_fecha ON public.consumo_tts (user_id, fecha DESC);
CREATE INDEX IF NOT EXISTS idx_consumo_tts_fecha ON public.consumo_tts (fecha);
ALTER TABLE public.consumo_tts ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE public.consumo_tts FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT ON TABLE public.consumo_tts TO authenticated;

DROP POLICY IF EXISTS "Creadores insertan su consumo TTS" ON public.consumo_tts;
CREATE POLICY "Creadores insertan su consumo TTS" ON public.consumo_tts FOR INSERT TO authenticated
    WITH CHECK ((SELECT auth.uid()) = user_id AND EXISTS (
        SELECT 1 FROM public.creadores_autorizados WHERE user_id = (SELECT auth.uid())
    ));
DROP POLICY IF EXISTS "Creadores consultan consumo TTS" ON public.consumo_tts;
CREATE POLICY "Creadores consultan consumo TTS" ON public.consumo_tts FOR SELECT TO authenticated
    USING (EXISTS (SELECT 1 FROM public.creadores_autorizados WHERE user_id = (SELECT auth.uid())));
COMMIT;

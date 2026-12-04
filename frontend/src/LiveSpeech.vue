<script setup>
import { onUnmounted, ref, watch } from 'vue'

const props = defineProps({ symbol: String })
const audio = ref(), status = ref(''), active = ref(false), transcript = ref('')
let peer, microphone, controller, connectTimer

function stop(message = 'Voice ended.') {
  controller?.abort()
  clearTimeout(connectTimer)
  const connection = peer
  peer = null
  connection?.close()
  microphone?.getTracks().forEach(track => track.stop())
  microphone = null
  if (audio.value) audio.value.srcObject = null
  active.value = false
  status.value = message
}

async function start() {
  const attempt = new AbortController()
  controller = attempt
  active.value = true
  transcript.value = ''
  status.value = 'Waiting for microphone permission…'
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    if (attempt.signal.aborted) {
      stream.getTracks().forEach(track => track.stop())
      return
    }
    microphone = stream
    status.value = 'Connecting to OpenAI Realtime…'
    connectTimer = setTimeout(() => stop('Voice connection timed out.'), 25000)
    const connection = new RTCPeerConnection()
    peer = connection
    for (const track of stream.getTracks()) connection.addTrack(track, stream)
    connection.ontrack = ({ streams }) => {
      if (peer === connection) audio.value.srcObject = streams[0]
    }
    connection.onconnectionstatechange = () => {
      if (peer === connection && ['failed', 'disconnected', 'closed'].includes(connection.connectionState))
        stop('Voice connection lost. Start a new session to retry.')
    }
    const events = connection.createDataChannel('oai-events')
    events.onopen = () => {
      if (peer !== connection) return
      clearTimeout(connectTimer)
      status.value = `Live voice · ${props.symbol} snapshot · microphone on`
    }
    events.onmessage = ({ data }) => {
      if (peer !== connection) return
      const event = JSON.parse(data)
      if (event.type === 'response.output_audio_transcript.done') transcript.value = event.transcript
      if (event.type === 'error' || (event.type === 'response.done' && event.response.status === 'failed'))
        stop('OpenAI Realtime reported a voice session error.')
    }
    await connection.setLocalDescription(await connection.createOffer())
    const reply = await fetch('/api/audio/session', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symbol: props.symbol, sdp: connection.localDescription.sdp }),
      signal: attempt.signal,
    })
    if (!reply.ok) throw new Error((await reply.json()).detail || 'Voice session unavailable.')
    await connection.setRemoteDescription({ type: 'answer', sdp: await reply.text() })
  } catch (error) {
    if (!attempt.signal.aborted) stop(error.name === 'NotAllowedError' ? 'Microphone permission was denied.' : error.message)
  }
}

watch(() => props.symbol, () => { if (active.value) stop('Symbol changed. Start voice to send the new snapshot.') })
onUnmounted(() => stop())
</script>

<template>
  <div class="chat-compose">
    <p class="micro">Voice sends microphone audio and a snapshot of {{ symbol }} observations and simulated activity to OpenAI.</p>
    <button class="feed-toggle" type="button" @click="active ? stop() : start()">{{ active ? 'End voice' : 'Start live voice' }}</button>
    <audio ref="audio" autoplay></audio>
    <p v-if="status" role="status">{{ status }}</p>
    <p v-if="transcript">{{ transcript }}</p>
  </div>
</template>

# 🐍 Jogo da Cobra - Raspberry Pi Pico

Um clássico jogo da cobra implementado em MicroPython para Raspberry Pi Pico com display IPS e controle por joystick analógico.

## 📋 Descrição

Este projeto implementa o famoso jogo Snake (Cobra) em um Raspberry Pi Pico, utilizando um display IPS colorido e um joystick analógico para controle. O jogo inclui funcionalidades modernas como obstáculos dinâmicos, sistema de pontuação e ranking dos melhores scores.

## 🎮 Características

- **Controle intuitivo**: Joystick analógico para movimentação da cobra
- **Gráficos otimizados**: Cores vibrantes adaptadas para display IPS RGB
- **Obstáculos dinâmicos**: Aparecem automaticamente conforme a pontuação aumenta
- **Sistema de ranking**: Armazena os 5 melhores scores
- **Bordas infinitas**: A cobra passa de um lado para outro da tela (wrap-around)
- **Feedback visual**: Bordas e contornos para melhor visualização

## 🔧 Hardware Necessário

- **Raspberry Pi Pico** (ou Pico W)
- **Display Pico Display 2.0** (IPS 320x240)
- **Joystick analógico** (2 eixos)
- **Conexões**:
  - Display via SPI (CS=17, DC=4, SCK=18, MOSI=19, BL=9)
  - Joystick nos pinos ADC (X=27, Y=26)

## 📁 Estrutura do Projeto

```
jogoCobra/
├── main.py          # Arquivo principal do jogo
├── lcd.py           # Classe para controle do LCD
├── README.md        # Este arquivo
└── .gitignore       # Arquivos ignorados pelo Git
```

## 🚀 Como Executar

1. **Prepare o hardware**:
   - Conecte o display Pico Display 2.0 ao Raspberry Pi Pico
   - Conecte o joystick analógico aos pinos ADC especificados

2. **Instale o MicroPython**:
   - Baixe e instale o firmware MicroPython no Pico
   - Certifique-se de ter as bibliotecas necessárias (`pimoroni_bus`, `picographics`)

3. **Carregue os arquivos**:
   - Transfira `main.py` e `lcd.py` para o Pico
   - Execute `main.py` ou renomeie para `main.py` para execução automática

## 🎯 Como Jogar

- **Movimento**: Use o joystick para controlar a direção da cobra
- **Objetivo**: Colete a comida (quadrados vermelhos) para crescer e ganhar pontos
- **Obstáculos**: Evite os obstáculos laranja que aparecem a cada 5 pontos
- **Game Over**: O jogo reinicia se a cobra colidir consigo mesma ou com obstáculos
- **Ranking**: Os melhores scores são exibidos automaticamente após cada game over

## ⚙️ Configurações

### Cores do Jogo
- **Fundo**: Azul escuro (10,10,30)
- **Cobra**: Verde vibrante (0,255,128)
- **Comida**: Vermelho chamativo (255,50,50)
- **Obstáculos**: Laranja vibrante (255,165,0)
- **Texto**: Branco puro (255,255,255)

### Parâmetros Ajustáveis
```python
CELL_SIZE = 12        # Tamanho das células do grid
THRESH_LOW = 1500     # Limite inferior do joystick
THRESH_HIGH = 2500    # Limite superior do joystick
tick_timer.init(freq=5)  # Velocidade do jogo (5 FPS)
```

## 🔧 Funcionalidades Técnicas

### Sistema de Display
- Utiliza `PicoGraphics` com suporte RGB332
- Backlight automático configurado
- Otimizado para display IPS com cores vibrantes

### Controle por Joystick
- Leitura ADC de 12 bits com threshold configurável
- Prevenção de movimentos reversos inválidos
- Resposta suave e precisa

### Mecânicas do Jogo
- Timer por interrupção para movimento consistente
- Sistema de wrap-around nas bordas
- Geração procedural de obstáculos
- Ranking persistente durante a sessão

## 🐛 Solução de Problemas

### Joystick não responde
- Verifique as conexões nos pinos 26 e 27
- Ajuste os valores `THRESH_LOW` e `THRESH_HIGH`

### Display não funciona
- Confirme as conexões SPI
- Verifique se as bibliotecas Pimoroni estão instaladas

### Jogo muito rápido/lento
- Modifique a frequência do timer: `tick_timer.init(freq=X)`

## 📚 Dependências

- **MicroPython** (versão compatível com Pico)
- **Bibliotecas Pimoroni**:
  - `pimoroni_bus`
  - `picographics`
- **Bibliotecas padrão**:
  - `machine` (Pin, ADC, Timer)
  - `time`
  - `random`

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para:
- Reportar bugs
- Sugerir melhorias
- Adicionar novas funcionalidades
- Melhorar a documentação

## 📝 Licença

Este projeto é disponibilizado sob licença livre para uso educacional e pessoal.

---

**Divirta-se jogando! 🐍🎮**
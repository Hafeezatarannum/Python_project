/**
 * Interactive Step-by-Step Automata Simulation Controller
 */

class AutomataSimulator {
    constructor(history, onStepCallback) {
        this.history = history || [];
        this.currentStep = 0;
        this.totalSteps = this.history.length;
        this.isPlaying = false;
        this.timer = null;
        this.speedMs = 300;
        this.onStepCallback = onStepCallback;
    }

    play() {
        if (this.isPlaying) return;
        this.isPlaying = true;
        this.timer = setInterval(() => {
            if (this.currentStep < this.totalSteps - 1) {
                this.stepForward();
            } else {
                this.pause();
            }
        }, this.speedMs);
    }

    pause() {
        this.isPlaying = false;
        if (this.timer) {
            clearInterval(this.timer);
            this.timer = null;
        }
    }

    reset() {
        this.pause();
        this.currentStep = 0;
        this.update();
    }

    stepForward() {
        if (this.currentStep < this.totalSteps - 1) {
            this.currentStep++;
            this.update();
        }
    }

    stepBackward() {
        if (this.currentStep > 0) {
            this.currentStep--;
            this.update();
        }
    }

    setSpeed(speedMs) {
        this.speedMs = speedMs;
        if (this.isPlaying) {
            this.pause();
            this.play();
        }
    }

    update() {
        if (this.history[this.currentStep] && this.onStepCallback) {
            this.onStepCallback(this.history[this.currentStep], this.currentStep, this.totalSteps);
        }
    }
}

window.AutomataSimulator = AutomataSimulator;

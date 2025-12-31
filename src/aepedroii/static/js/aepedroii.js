"use strict";

// =============================================================================
// MENU MOBILE
// =============================================================================
const mobileToggle = document.getElementById('mobileToggle');
const navMenu = document.getElementById('navMenu');

if (mobileToggle && navMenu) {
    mobileToggle.addEventListener('click', () => {
        navMenu.classList.toggle('active');
        const icon = mobileToggle.querySelector('i');
        if (icon) {
            icon.classList.toggle('fa-bars');
            icon.classList.toggle('fa-times');
        }
    });

    // Fechar menu ao clicar em um link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            navMenu.classList.remove('active');
            const icon = mobileToggle.querySelector('i');
            if (icon) {
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        });
    });
}

// =============================================================================
// CARROSSEL DE ALERTAS
// =============================================================================
(function() {
    const slides = document.querySelectorAll('.alert-slide');
    const dots = document.querySelectorAll('.alert-dot');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const carousel = document.querySelector('.alert-carousel');

    let currentSlide = 0;
    let slideInterval = null;

    if (slides.length === 0) return;

    console.log(`Carrossel inicializado com ${slides.length} slides`);

    // Função para mostrar slide específico
    function showSlide(n) {
        if (n >= slides.length) {
            currentSlide = 0;
        } else if (n < 0) {
            currentSlide = slides.length - 1;
        } else {
            currentSlide = n;
        }

        slides.forEach((slide, index) => {
            slide.classList.remove('active');
            if (index === currentSlide) {
                slide.style.display = 'block';
                void slide.offsetWidth;
                slide.classList.add('active');
            } else {
                slide.style.display = 'none';
            }
        });

        dots.forEach((dot, index) => {
            if (index === currentSlide) {
                dot.classList.add('active');
            } else {
                dot.classList.remove('active');
            }
        });

        console.log(`Mostrando slide ${currentSlide + 1} de ${slides.length}`);
    }

    function nextSlide() {
        currentSlide++;
        showSlide(currentSlide);
    }

    function prevSlide() {
        currentSlide--;
        showSlide(currentSlide);
    }

    function startAutoPlay() {
        if (slides.length <= 1) return;

        // Limpar qualquer intervalo existente
        stopAutoPlay();

        // Iniciar novo intervalo
        slideInterval = setInterval(() => {
            nextSlide();
        }, 5000);

        console.log('Auto-play iniciado');
    }

    function stopAutoPlay() {
        if (slideInterval) {
            clearInterval(slideInterval);
            slideInterval = null;
            console.log('Auto-play parado');
        }
    }

    // Event listeners para botões
    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            nextSlide();
            stopAutoPlay();
            setTimeout(startAutoPlay, 10000);
        });
    }

    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            prevSlide();
            stopAutoPlay();
            setTimeout(startAutoPlay, 10000);
        });
    }

    // Event listeners para dots
    dots.forEach((dot, index) => {
        dot.addEventListener('click', function() {
            showSlide(index);
            stopAutoPlay();
            setTimeout(startAutoPlay, 10000);
        });
    });

    // Pausar/retomar ao passar mouse
    if (carousel) {
        carousel.addEventListener('mouseenter', () => {
            stopAutoPlay();
        });

        carousel.addEventListener('mouseleave', () => {
            startAutoPlay();
        });

        // Suporte para touch/swipe
        let touchStartX = 0;
        let touchEndX = 0;

        carousel.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
        }, { passive: true });

        carousel.addEventListener('touchend', (e) => {
            touchEndX = e.changedTouches[0].screenX;
            const diff = touchStartX - touchEndX;

            if (Math.abs(diff) > 50) {
                if (diff > 0) nextSlide();
                else prevSlide();
                stopAutoPlay();
                setTimeout(startAutoPlay, 10000);
            }
        }, { passive: true });
    }

    // Pausar quando tab não estiver visível
    document.addEventListener('visibilitychange', () => {
        if (document.hidden) {
            stopAutoPlay();
        } else {
            startAutoPlay();
        }
    });

    // INICIALIZAÇÃO
    showSlide(0);

    // Iniciar auto-play após pequeno delay
    if (slides.length > 1) {
        setTimeout(() => {
            startAutoPlay();
            console.log('Carrossel pronto e em execução');
        }, 100);
    } else {
        // Esconder controles se só tiver 1 slide
        if (prevBtn) prevBtn.style.display = 'none';
        if (nextBtn) nextBtn.style.display = 'none';
        const dotsContainer = document.querySelector('.alert-dots');
        if (dotsContainer) dotsContainer.style.display = 'none';
        console.log('Apenas 1 slide, auto-play desabilitado');
    }
})(); // <-- PONTO E VÍRGULA CRÍTICO!

// =============================================================================
// COPIAR CÓDIGO PIX
// =============================================================================
(function() {
    const copyPixBtn = document.getElementById('copyPixBtn');
    const pixCode = document.getElementById('pixCode');

    if (!copyPixBtn || !pixCode) return;

    copyPixBtn.addEventListener('click', function() {
        const textToCopy = pixCode.textContent || pixCode.innerText;

        // Método moderno - Clipboard API
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(textToCopy)
                .then(() => {
                    showCopySuccess();
                })
                .catch(() => {
                    fallbackCopy();
                });
        } else {
            fallbackCopy();
        }

        function fallbackCopy() {
            const range = document.createRange();
            range.selectNode(pixCode);
            window.getSelection().removeAllRanges();
            window.getSelection().addRange(range);

            try {
                document.execCommand('copy');
                window.getSelection().removeAllRanges();
                showCopySuccess();
            } catch (err) {
                console.error('Erro ao copiar:', err);
                alert('Não foi possível copiar automaticamente. Por favor, copie manualmente.');
            }
        }

        function showCopySuccess() {
            const originalText = copyPixBtn.innerHTML;
            const originalBgColor = copyPixBtn.style.backgroundColor;
            const originalColor = copyPixBtn.style.color;

            copyPixBtn.innerHTML = '<i class="fas fa-check"></i> Chave Copiada!';
            copyPixBtn.style.backgroundColor = '#2c5e3e';
            copyPixBtn.style.color = 'white';

            setTimeout(() => {
                copyPixBtn.innerHTML = originalText;
                copyPixBtn.style.backgroundColor = originalBgColor;
                copyPixBtn.style.color = originalColor;
            }, 2000);
        }
    });
})();

// =============================================================================
// VALIDAÇÃO DO FORMULÁRIO DE CONTATO
// =============================================================================
(function() {
    const contactForm = document.getElementById('contactForm');

    if (!contactForm) return;

    contactForm.addEventListener('submit', function(e) {
        // Obter campos do formulário
        const name = this.querySelector('[name="name"]');
        const email = this.querySelector('[name="email"]');
        const phone = this.querySelector('[name="phone"]');
        const assunto = this.querySelector('[name="assunto"]');
        const mensagem = this.querySelector('[name="mensagem"]');

        let isValid = true;
        let errorMessages = [];

        // Validar nome
        if (!name || !name.value.trim()) {
            isValid = false;
            errorMessages.push('Por favor, preencha seu nome.');
            if (name) {
                name.classList.add('is-invalid');
                if (isValid) name.focus();
            }
        }

        // Validar assunto
        if (!assunto || !assunto.value || assunto.value === '') {
            isValid = false;
            errorMessages.push('Por favor, selecione um assunto.');
            if (assunto) {
                assunto.classList.add('is-invalid');
                if (isValid) assunto.focus();
            }
        }

        // Validar mensagem
        if (!mensagem || !mensagem.value.trim()) {
            isValid = false;
            errorMessages.push('Por favor, escreva sua mensagem.');
            if (mensagem) {
                mensagem.classList.add('is-invalid');
                if (isValid) mensagem.focus();
            }
        }

        // Validar que tem pelo menos email OU telefone
        const hasEmail = email && email.value.trim();
        const hasPhone = phone && phone.value.trim();

        if (!hasEmail && !hasPhone) {
            isValid = false;
            errorMessages.push('Por favor, forneça pelo menos um meio de contato (e-mail ou telefone).');
            if (email) {
                email.classList.add('is-invalid');
                if (isValid) email.focus();
            }
            if (phone) {
                phone.classList.add('is-invalid');
            }
        }

        // Se não for válido, impedir envio e mostrar erros
        if (!isValid) {
            e.preventDefault();

            // Mostrar primeiro erro em alert
            if (errorMessages.length > 0) {
                alert(errorMessages[0]);
            }

            return false;
        }

        // Se chegou aqui, o formulário é válido e será enviado normalmente
        console.log('Formulário válido, enviando...');

        // Mostrar indicador de carregamento
        const submitBtn = this.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';
        }

        // Permitir o envio do formulário
        return true;
    });

    // Remover classe de erro quando usuário começar a digitar
    const formInputs = contactForm.querySelectorAll('input, select, textarea');
    formInputs.forEach(input => {
        input.addEventListener('input', function() {
            this.classList.remove('is-invalid');
        });

        input.addEventListener('change', function() {
            this.classList.remove('is-invalid');
        });
    });
})();

// =============================================================================
// SMOOTH SCROLLING
// =============================================================================
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();

        const targetId = this.getAttribute('href');
        if (targetId === '#') return;

        const targetElement = document.querySelector(targetId);
        if (targetElement) {
            const headerHeight = 80;
            const targetPosition = targetElement.offsetTop - headerHeight;

            window.scrollTo({
                top: targetPosition,
                behavior: 'smooth'
            });
        }
    });
});

// =============================================================================
// HEADER SCROLL EFFECT
// =============================================================================
window.addEventListener('scroll', function() {
    const header = document.querySelector('header');
    if (header) {
        if (window.scrollY > 100) {
            header.style.backgroundColor = 'rgba(255, 255, 255, 0.98)';
            header.style.boxShadow = '0 5px 20px rgba(0, 0, 0, 0.1)';
        } else {
            header.style.backgroundColor = 'rgba(255, 255, 255, 0.95)';
            header.style.boxShadow = '0 5px 15px rgba(0, 0, 0, 0.1)';
        }
    }
});

// =============================================================================
// AUTO-HIDE MESSAGES
// =============================================================================
document.addEventListener('DOMContentLoaded', function() {
    const messages = document.querySelectorAll('.messages-container .alert');

    messages.forEach(message => {
        // Auto-esconder mensagens após 5 segundos
        setTimeout(() => {
            message.style.transition = 'opacity 0.5s ease';
            message.style.opacity = '0';

            setTimeout(() => {
                message.remove();
            }, 500);
        }, 5000);

        // Permitir fechar mensagem ao clicar
        message.style.cursor = 'pointer';
        message.addEventListener('click', function() {
            this.style.transition = 'opacity 0.3s ease';
            this.style.opacity = '0';

            setTimeout(() => {
                this.remove();
            }, 300);
        });
    });
});

// =============================================================================
// MODAL DE INFORMAÇÕES
// =============================================================================
(function() {
    const modalButtons = document.querySelectorAll('.btn-info-modal');
    const modals = document.querySelectorAll('.modal');

    if (modalButtons.length === 0) return;

    function openModal(modalId) {
        const modal = document.getElementById(modalId);
        if (!modal) return;

        // Parar auto-play do carrossel
        const carouselSection = document.querySelector('.alert-carousel');
        if (carouselSection) {
            carouselSection.dispatchEvent(new Event('mouseenter'));
        }

        document.body.classList.add('modal-open');
        modal.style.display = 'flex';

        // Forçar reflow para animação
        void modal.offsetWidth;

        modal.classList.add('active');

        const closeBtn = modal.querySelector('.modal-close');
        if (closeBtn) setTimeout(() => closeBtn.focus(), 100);
    }

    function closeModal(modal) {
        if (!modal) return;

        const modalContent = modal.querySelector('.modal-content');

        // Adicionar classe de fechamento para animação reversa
        if (modalContent) {
            modalContent.style.animation = 'modalSlideOut 0.3s ease-out forwards';
        }

        // Remover classe active para fade out do overlay
        modal.classList.remove('active');

        // Aguardar animação antes de esconder completamente
        setTimeout(() => {
            modal.style.display = 'none';
            document.body.classList.remove('modal-open');

            // Resetar animação para próxima abertura
            if (modalContent) {
                modalContent.style.animation = '';
            }

            // Retomar auto-play do carrossel
            const carouselSection = document.querySelector('.alert-carousel');
            if (carouselSection) {
                carouselSection.dispatchEvent(new Event('mouseleave'));
            }
        }, 300);
    }

    modalButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            openModal(button.getAttribute('data-modal-id'));
        });
    });

    modals.forEach(modal => {
        const overlay = modal.querySelector('.modal-overlay');
        if (overlay) {
            overlay.addEventListener('click', () => closeModal(modal));
        }

        modal.querySelectorAll('.modal-close, .modal-close-btn').forEach(btn => {
            btn.addEventListener('click', () => closeModal(modal));
        });
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            const activeModal = document.querySelector('.modal.active');
            if (activeModal) closeModal(activeModal);
        }
    });
})();
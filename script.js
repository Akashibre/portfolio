$(document).ready(function(){
    $(window).scroll(function(){
        // sticky navbar on scroll script
        if(this.scrollY > 20){
            $('.navbar').addClass("sticky");
        }else{
            $('.navbar').removeClass("sticky");
        }
        
        // scroll-up button show/hide script
        if(this.scrollY > 500){
            $('.scroll-up-btn').addClass("show");
        }else{
            $('.scroll-up-btn').removeClass("show");
        }
    });

    // slide-up script
    $('.scroll-up-btn').click(function(){
        $('html').animate({scrollTop: 0});
        // removing smooth scroll on slide-up button click
        $('html').css("scrollBehavior", "auto");
    });

    $('.navbar .menu li a').click(function(){
        // applying again smooth scroll on menu items click
        $('html').css("scrollBehavior", "smooth");
        // close mobile menu
        $('.navbar .menu').removeClass("active");
        $('.menu-btn i').removeClass("active");
    });

    // toggle menu/navbar script
    $('.menu-btn').click(function(){
        $('.navbar .menu').toggleClass("active");
        $('.menu-btn i').toggleClass("active");
    });

    // typing text animation script
    if($('.typing').length) {
        var typed = new Typed(".typing", {
            strings: ["Développeur", "Analyste de données"],
            typeSpeed: 100,
            backSpeed: 60,
            loop: true
        });
    }

    if($('.typing-2').length) {
        var typed2 = new Typed(".typing-2", {
            strings: ["Développeur", "Analyste de données"],
            typeSpeed: 100,
            backSpeed: 60,
            loop: true
        });
    }

    // owl carousel script
    if($('.carousel').length) {
        $('.carousel').owlCarousel({
            margin: 20,
            loop: true,
            autoplay: true,
            autoplayTimeOut: 2000,
            autoplayHoverPause: true,
            responsive: {
                0:{
                    items: 1,
                    nav: false
                },
                600:{
                    items: 2,
                    nav: false
                },
                1000:{
                    items: 3,
                    nav: false
                }
            }
        });
    }

    // Déterminer la page actuelle et marquer le lien comme actif
    var currentPage = window.location.pathname.split('/').pop();
    if (currentPage === '' || currentPage === 'index.html') {
        $('a[href="index.html"]').addClass('active-page');
    } else {
        $('a[href="' + currentPage + '"]').addClass('active-page');
    }
    
    // Toggle collapse for stage sections
    $('.stage-card .stage-header').on('click', function() {
        const card = $(this).closest('.stage-card');
        const body = card.find('.stage-body');
        body.slideToggle(200);
        card.toggleClass('collapsed');
    });
    
});

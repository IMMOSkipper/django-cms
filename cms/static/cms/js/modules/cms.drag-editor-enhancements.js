/*
 * CMS Drag Editor Enhancements
 * Adds alignment guides, drop zone highlights, and smart snapping to the CMS drag editor
 * Depends on: jQuery, jQuery UI Sortable, jQuery UI NestedSortable
 */

(function($) {
    'use strict';

    // Configuration
    const SNAP_DISTANCE = 10; // 10px snap distance
    const GUIDE_COLOR = '#2196F3'; // Blue color for alignment guides
    const GUIDE_WIDTH = 2; // 2px guide width
    const DROP_ZONE_HIGHLIGHT_COLOR = 'rgba(33, 150, 243, 0.2)'; // Semi-transparent blue for drop zones
    const DROP_ZONE_BORDER_COLOR = '#2196F3'; // Blue border for drop zones

    // Global variables
    let $guides, $currentHelper, $currentPlaceholder;
    let isDragging = false;
    let observer = null;

    // Initialize the enhancements
    $.fn.cmsDragEditorEnhancements = function(options) {
        const settings = $.extend({}, $.fn.cmsDragEditorEnhancements.defaults, options);

        return this.each(function() {
            const $container = $(this);

            // Initialize alignment guides
            initGuides();

            // Initialize MutationObserver to watch for changes in the editor
            initMutationObserver($container);

            // Extend jQuery UI Sortable
            enhanceSortable($container, settings);
        });
    };

    // Default options
    $.fn.cmsDragEditorEnhancements.defaults = {
        snapDistance: SNAP_DISTANCE,
        guideColor: GUIDE_COLOR,
        guideWidth: GUIDE_WIDTH,
        dropZoneHighlightColor: DROP_ZONE_HIGHLIGHT_COLOR,
        dropZoneBorderColor: DROP_ZONE_BORDER_COLOR
    };

    // Initialize alignment guides
    function initGuides() {
        $guides = $('<div class="cms-drag-guides"></div>').css({
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            pointerEvents: 'none',
            zIndex: 999999
        }).appendTo('body');

        // Create guide elements
        $guides.append('<div class="cms-guide cms-guide-horizontal"></div>');
        $guides.append('<div class="cms-guide cms-guide-vertical"></div>');

        // Style guides
        $('.cms-guide').css({
            position: 'absolute',
            background: GUIDE_COLOR,
            opacity: 0,
            transition: 'opacity 0.1s ease'
        });

        $('.cms-guide-horizontal').css({
            height: GUIDE_WIDTH + 'px',
            left: 0,
            right: 0
        });

        $('.cms-guide-vertical').css({
            width: GUIDE_WIDTH + 'px',
            top: 0,
            bottom: 0
        });
    }

    // Initialize MutationObserver
    function initMutationObserver($container) {
        observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
                if (mutation.addedNodes.length > 0) {
                    // Handle added nodes
                    $(mutation.addedNodes).each(function() {
                        if ($(this).hasClass('ui-sortable') || $(this).parents('.ui-sortable').length) {
                            enhanceSortable($(this));
                        }
                    });
                }
            });
        });

        observer.observe($container[0], {
            childList: true,
            subtree: true,
            attributes: false,
            characterData: false
        });
    }

    // Enhance jQuery UI Sortable
    function enhanceSortable($container, settings) {
        // Check if already enhanced
        if ($container.data('cms-drag-enhanced')) return;

        $container.data('cms-drag-enhanced', true);

        // Get the current sortable instance
        const sortable = $container.data('ui-sortable') || $container.data('mjs-nestedSortable');

        if (!sortable) return;

        // Override sortable methods
        const originalMouseStart = sortable._mouseStart;
        const originalMouseDrag = sortable._mouseDrag;
        const originalMouseStop = sortable._mouseStop;

        // Override _mouseStart
        sortable._mouseStart = function(event, overrideHandle, noActivation) {
            const result = originalMouseStart.apply(this, arguments);
            
            if (this.options.disabled) return result;

            isDragging = true;
            $currentHelper = this.helper;
            $currentPlaceholder = this.placeholder;

            // Show drop zone highlight
            highlightDropZones(true);

            return result;
        };

        // Override _mouseDrag
        sortable._mouseDrag = function(event) {
            const result = originalMouseDrag.apply(this, arguments);

            if (!isDragging) return result;

            // Update alignment guides
            updateAlignmentGuides(event);

            // Apply smart snapping
            applySmartSnapping();

            return result;
        };

        // Override _mouseStop
        sortable._mouseStop = function(event, noPropagation) {
            const result = originalMouseStop.apply(this, arguments);

            isDragging = false;
            hideGuides();
            highlightDropZones(false);

            return result;
        };
    }

    // Update alignment guides
    function updateAlignmentGuides(event) {
        if (!$currentHelper || !isDragging) return;

        const helperOffset = $currentHelper.offset();
        const helperWidth = $currentHelper.outerWidth();
        const helperHeight = $currentHelper.outerHeight();

        // Helper positions
        const helperLeft = helperOffset.left;
        const helperRight = helperOffset.left + helperWidth;
        const helperTop = helperOffset.top;
        const helperBottom = helperOffset.top + helperHeight;
        const helperCenterX = helperLeft + helperWidth / 2;
        const helperCenterY = helperTop + helperHeight / 2;

        // Check alignment with all other elements
        let foundAlignment = false;

        $('.ui-sortable-item').not($currentHelper).each(function() {
            const $item = $(this);
            const itemOffset = $item.offset();
            const itemWidth = $item.outerWidth();
            const itemHeight = $item.outerHeight();

            // Item positions
            const itemLeft = itemOffset.left;
            const itemRight = itemOffset.left + itemWidth;
            const itemTop = itemOffset.top;
            const itemBottom = itemOffset.top + itemHeight;
            const itemCenterX = itemLeft + itemWidth / 2;
            const itemCenterY = itemTop + itemHeight / 2;

            // Check horizontal alignment
            const diffLeft = Math.abs(helperLeft - itemLeft);
            const diffRight = Math.abs(helperRight - itemRight);
            const diffCenterX = Math.abs(helperCenterX - itemCenterX);

            // Check vertical alignment
            const diffTop = Math.abs(helperTop - itemTop);
            const diffBottom = Math.abs(helperBottom - itemBottom);
            const diffCenterY = Math.abs(helperCenterY - itemCenterY);

            // Show guides if alignment is within snap distance
            if (diffLeft <= SNAP_DISTANCE || diffRight <= SNAP_DISTANCE || diffCenterX <= SNAP_DISTANCE) {
                showVerticalGuide(diffLeft <= SNAP_DISTANCE ? itemLeft : (diffRight <= SNAP_DISTANCE ? itemRight : itemCenterX));
                foundAlignment = true;
            }

            if (diffTop <= SNAP_DISTANCE || diffBottom <= SNAP_DISTANCE || diffCenterY <= SNAP_DISTANCE) {
                showHorizontalGuide(diffTop <= SNAP_DISTANCE ? itemTop : (diffBottom <= SNAP_DISTANCE ? itemBottom : itemCenterY));
                foundAlignment = true;
            }
        });

        if (!foundAlignment) {
            hideGuides();
        }
    }

    // Show vertical guide
    function showVerticalGuide(left) {
        $('.cms-guide-vertical').css({
            left: left + 'px',
            opacity: 1
        });
    }

    // Show horizontal guide
    function showHorizontalGuide(top) {
        $('.cms-guide-horizontal').css({
            top: top + 'px',
            opacity: 1
        });
    }

    // Hide all guides
    function hideGuides() {
        $('.cms-guide').css('opacity', 0);
    }

    // Highlight drop zones
    function highlightDropZones(show) {
        if (show) {
            $('.ui-sortable').each(function() {
                $(this).css({
                    outline: '2px solid ' + DROP_ZONE_BORDER_COLOR,
                    background: DROP_ZONE_HIGHLIGHT_COLOR
                });
            });
        } else {
            $('.ui-sortable').css({
                outline: '',
                background: ''
            });
        }
    }

    // Apply smart snapping
    function applySmartSnapping() {
        if (!$currentHelper || !isDragging) return;

        const helperOffset = $currentHelper.offset();
        const helperWidth = $currentHelper.outerWidth();
        const helperHeight = $currentHelper.outerHeight();

        // Helper positions
        const helperLeft = helperOffset.left;
        const helperRight = helperOffset.left + helperWidth;
        const helperTop = helperOffset.top;
        const helperBottom = helperOffset.top + helperHeight;
        const helperCenterX = helperLeft + helperWidth / 2;
        const helperCenterY = helperTop + helperHeight / 2;

        // Check snapping with all other elements
        let snapX = false;
        let snapY = false;

        $('.ui-sortable-item').not($currentHelper).each(function() {
            const $item = $(this);
            const itemOffset = $item.offset();
            const itemWidth = $item.outerWidth();
            const itemHeight = $item.outerHeight();

            // Item positions
            const itemLeft = itemOffset.left;
            const itemRight = itemOffset.left + itemWidth;
            const itemTop = itemOffset.top;
            const itemBottom = itemOffset.top + itemHeight;
            const itemCenterX = itemLeft + itemWidth / 2;
            const itemCenterY = itemTop + itemHeight / 2;

            // Check horizontal snapping
            const diffLeft = Math.abs(helperLeft - itemLeft);
            const diffRight = Math.abs(helperRight - itemRight);
            const diffCenterX = Math.abs(helperCenterX - itemCenterX);

            // Check vertical snapping
            const diffTop = Math.abs(helperTop - itemTop);
            const diffBottom = Math.abs(helperBottom - itemBottom);
            const diffCenterY = Math.abs(helperCenterY - itemCenterY);

            // Apply snapping if within snap distance
            if (diffLeft <= SNAP_DISTANCE) {
                $currentHelper.css('left', (itemLeft - helperOffset.left) + 'px');
                snapX = true;
            } else if (diffRight <= SNAP_DISTANCE) {
                $currentHelper.css('left', (itemRight - helperRight) + 'px');
                snapX = true;
            } else if (diffCenterX <= SNAP_DISTANCE) {
                $currentHelper.css('left', (itemCenterX - helperCenterX) + 'px');
                snapX = true;
            }

            if (diffTop <= SNAP_DISTANCE) {
                $currentHelper.css('top', (itemTop - helperOffset.top) + 'px');
                snapY = true;
            } else if (diffBottom <= SNAP_DISTANCE) {
                $currentHelper.css('top', (itemBottom - helperBottom) + 'px');
                snapY = true;
            } else if (diffCenterY <= SNAP_DISTANCE) {
                $currentHelper.css('top', (itemCenterY - helperCenterY) + 'px');
                snapY = true;
            }
        });

        // Also snap to window edges
        if (!snapX) {
            const windowLeft = $(window).scrollLeft();
            const windowRight = $(window).scrollLeft() + $(window).width();
            
            const diffWindowLeft = Math.abs(helperLeft - windowLeft);
            const diffWindowRight = Math.abs(helperRight - windowRight);
            
            if (diffWindowLeft <= SNAP_DISTANCE) {
                $currentHelper.css('left', (windowLeft - helperOffset.left) + 'px');
            } else if (diffWindowRight <= SNAP_DISTANCE) {
                $currentHelper.css('left', (windowRight - helperRight) + 'px');
            }
        }

        if (!snapY) {
            const windowTop = $(window).scrollTop();
            const windowBottom = $(window).scrollTop() + $(window).height();
            
            const diffWindowTop = Math.abs(helperTop - windowTop);
            const diffWindowBottom = Math.abs(helperBottom - windowBottom);
            
            if (diffWindowTop <= SNAP_DISTANCE) {
                $currentHelper.css('top', (windowTop - helperOffset.top) + 'px');
            } else if (diffWindowBottom <= SNAP_DISTANCE) {
                $currentHelper.css('top', (windowBottom - helperBottom) + 'px');
            }
        }
    }

    // Cleanup function
    $.fn.cmsDragEditorEnhancements.destroy = function() {
        if (observer) {
            observer.disconnect();
            observer = null;
        }
        
        $guides.remove();
        $(document).off('.cmsDragEditor');
    };

})(jQuery);

// Initialize the enhancements when DOM is ready
$(document).ready(function() {
    // Apply enhancements to all existing sortable containers
    $('.ui-sortable, .mjs-nestedSortable').cmsDragEditorEnhancements();
});
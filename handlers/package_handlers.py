import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

async def show_package_options(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show token information and let user select between Cheap Dex Screener and Volume Boost."""
    try:
        token_info = context.user_data.get('token_info')
        if not token_info:
            if update.callback_query:
                await update.callback_query.message.reply_text(
                    "❌ Token information is missing. Please start again with /start."
                )
            else:
                await update.message.reply_text(
                    "❌ Token information is missing. Please start again with /start."
                )
            return
        service_keyboard = [
            [InlineKeyboardButton("Cheap Dex Screener", callback_data="cheap_dex_screener")],
            [InlineKeyboardButton("Volume Boost", callback_data="volume_boost")]
        ]
        reply_markup = InlineKeyboardMarkup(service_keyboard)
        token_address = context.user_data.get('token_address', '')
        token_name = token_info.get('name', 'Unknown')
        token_symbol = token_info.get('symbol', 'N/A')
        price = token_info.get('price', 0)
        decimals = token_info.get('decimals', 9)
        formatted_price = f"${price:.{decimals}f}" if price > 0 else "Price not available"
        token_type = token_info.get('token_type', 'Standard')
        type_emoji = "🔥" if token_type == "Raydium/Pump.fun" else "ℹ️"
        message = (
            f"🚀 *Token Information*\n\n"
            f"🔹 Name: `{token_name}`\n"
            f"🔸 Symbol: `{token_symbol}`\n"
            f"💰 Price: `{formatted_price}`\n"
            f"🔺 Address: `{token_address}`\n"
            f"{type_emoji} Type: `{token_type}`\n"
        )
        if token_info.get('description'):
            message += f"\n📝 *Description:*\n`{token_info['description']}`\n"
        if token_info.get('social_links'):
            message += "\n🔗 *Social Links:*\n"
            for link in token_info['social_links']:
                message += f"• `{link['label']}`: {link['url']}\n"
        message += "\n*Select a service:*"
        if update.callback_query:
            try:
                with open('media/packages/services.png', 'rb') as photo:
                    await update.callback_query.message.reply_photo(
                        photo=photo,
                        caption=message,
                        reply_markup=reply_markup,
                        parse_mode='MarkdownV2'
                    )
                await update.callback_query.message.delete()
            except Exception as photo_error:
                logger.error(f"Error sending photo: {photo_error}")
                try:
                    await update.callback_query.edit_message_text(
                        text=message,
                        reply_markup=reply_markup,
                        parse_mode='MarkdownV2'
                    )
                except Exception as edit_error:
                    logger.error(f"Error editing message: {edit_error}")
                    await update.callback_query.message.reply_text(
                        text=message,
                        reply_markup=reply_markup,
                        parse_mode='MarkdownV2'
                    )
        else:
            try:
                with open('media/packages/services.png', 'rb') as photo:
                    await update.message.reply_photo(
                        photo=photo,
                        caption=message,
                        reply_markup=reply_markup,
                        parse_mode='MarkdownV2'
                    )
            except Exception as photo_error:
                logger.error(f"Error sending photo: {photo_error}")
                await update.message.reply_text(
                    text=message,
                    reply_markup=reply_markup,
                    parse_mode='MarkdownV2'
                )
        logger.info(f"Token info and service selection shown for token: {token_address}")
    except Exception as e:
        logger.error(f"Error in show_package_options: {e}", exc_info=True)
        error_message = "Sorry, something went wrong. Please try again."
        error_keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back_to_main")]]
        if update.callback_query:
            try:
                await update.callback_query.edit_message_text(
                    text=error_message,
                    reply_markup=InlineKeyboardMarkup(error_keyboard)
                )
            except Exception:
                await update.callback_query.message.reply_text(
                    text=error_message,
                    reply_markup=InlineKeyboardMarkup(error_keyboard)
                )
        else:
            await update.message.reply_text(
                text=error_message,
                reply_markup=InlineKeyboardMarkup(error_keyboard)
            )

async def show_payment_details(query, package, context):
    """Show payment details for selected package."""
    try:
        token_info = context.user_data.get('token_info')
        token_address = context.user_data.get('token_address', '')
        token_name = token_info.get('name', 'Unknown')
        token_symbol = token_info.get('symbol', 'N/A')
        context.user_data['selected_package'] = package
        payment_message = (
            f"🎯 *Token Boost Payment*\n\n"
            f"*Token:* `{token_name} ({token_symbol})`\n"
            f"*Address:* `{token_address}`\n"
        )
        if token_info.get('description'):
            payment_message += f"\n📝 *Description:*\n`{token_info['description']}`\n"
        if token_info.get('social_links'):
            payment_message += "\n🔗 *Social Links:*\n"
            for link in token_info['social_links']:
                payment_message += f"• `{link['label']}`: {link['url']}\n"
        payment_message += (
            f"\n📊 *Selected Package:*\n"
            f"• Duration: `{package['duration']}`\n"
            f"• Price: `{package['price']} SOL`\n\n"
            f"💳 *Payment Details:*\n"
            f"Send `{package['price']} SOL` to:\n"
            f"`54sBoKPai8EWptDfioiANfi9MvZkQq4PXDis89AtYoNX`\n\n"
            f"📝 *Package Benefits:*\n"
            f"• Trending visibility for `{package['duration']}`\n"
            f"• Front page announcement\n"
            f"• Top position on Trending Board\n"
            f"• Price alerts to 30k\\+ investors\n\n"
            f"💡 You can pay in parts — share this message to chip in with others\\!\n\n"
            f"⚠️ After sending payment, please send a screenshot of the transaction\\.\n\n"
            f"Need help\\? Contact @Fatality\\_bot"
        )
        keyboard = [
            [InlineKeyboardButton("🔄 Change Package", callback_data="back_to_packages")],
            [InlineKeyboardButton("❓ Need Help?", callback_data="contact_support")],
            [InlineKeyboardButton("🔙 Back", callback_data="back_to_packages")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        try:
            await query.edit_message_text(
                text=payment_message,
                reply_markup=reply_markup,
                parse_mode='MarkdownV2'
            )
        except Exception as edit_error:
            logger.error(f"Error editing message: {edit_error}")
            try:
                await query.message.reply_text(
                    text=payment_message,
                    reply_markup=reply_markup,
                    parse_mode='MarkdownV2'
                )
            except Exception as reply_error:
                logger.error(f"Error sending new message: {reply_error}")
                plain_message = (
                    f"🎯 Token Boost Payment\n\n"
                    f"Token: {token_name} ({token_symbol})\n"
                    f"Address: {token_address}\n\n"
                )
                if token_info.get('description'):
                    plain_message += f"\nDescription:\n{token_info['description']}\n"
                if token_info.get('social_links'):
                    plain_message += "\nSocial Links:\n"
                    for link in token_info['social_links']:
                        plain_message += f"• {link['label']}: {link['url']}\n"
                plain_message += (
                    f"\nSelected Package:\n"
                    f"• Duration: {package['duration']}\n"
                    f"• Price: {package['price']} SOL\n\n"
                    f"Payment Details:\n"
                    f"Send {package['price']} SOL to:\n"
                    f"54sBoKPai8EWptDfioiANfi9MvZkQq4PXDis89AtYoNX\n\n"
                    f"Package Benefits:\n"
                    f"• Trending visibility for {package['duration']}\n"
                    f"• Front page announcement\n"
                    f"• Top position on Trending Board\n"
                    f"• Price alerts to 30k+ investors\n\n"
                    f"💡 You can pay in parts — share this message to chip in with others!\n\n"
                    f"⚠️ After sending payment, please send a screenshot of the transaction.\n\n"
                    f"Need help? Contact @Fatality_bot"
                )
                await query.message.reply_text(
                    text=plain_message,
                    reply_markup=reply_markup
                )
        context.user_data['waiting_for_payment'] = True
        logger.info(f"Payment details shown for package: {package['duration']}")
    except Exception as e:
        logger.error(f"Error in show_payment_details: {e}", exc_info=True)
        try:
            await query.answer("Error showing payment details. Please try again.")
            await query.message.reply_text(
                "Sorry, something went wrong. Please try again.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_to_packages")]])
            )
        except Exception as final_error:
            logger.error(f"Final error in show_payment_details: {final_error}") 

def get_volume_package_by_key(key):
    packages = {
        "1hour": {"duration": "1 Hour", "price": 0.5},
        "3hours": {"duration": "3 Hours", "price": 1.0},
        "6hours": {"duration": "6 Hours", "price": 1.5},
        "12hours": {"duration": "12 Hours", "price": 2.0},
        "24hours": {"duration": "24 Hours", "price": 3.0},
    }
    return packages.get(key)

async def show_volume_boost_packages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show available volume boost packages for user to choose."""
    packages = {
        "1hour": {"duration": "1 Hour", "price": 0.5},
        "3hours": {"duration": "3 Hours", "price": 1.0},
        "6hours": {"duration": "6 Hours", "price": 1.5},
        "12hours": {"duration": "12 Hours", "price": 2.0},
        "24hours": {"duration": "24 Hours", "price": 3.0},
    }
    keyboard = [
        [InlineKeyboardButton(f"{pkg['duration']} - {pkg['price']} SOL", callback_data=f"package_{key}")]
        for key, pkg in packages.items()
    ]
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="back_to_main")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    message = "📦 *Select a Volume Boost Package:*\n\n"
    for key, pkg in packages.items():
        message += f"• {pkg['duration']}: `{pkg['price']} SOL`\n"
    message += "\nChoose a package to see payment details."
    try:
        if update.callback_query:
            try:
                with open('media/volume/volume.png', 'rb') as photo:
                    await update.callback_query.message.reply_photo(
                        photo=photo,
                        caption=message,
                        reply_markup=reply_markup,
                        parse_mode='Markdown'
                    )
            except Exception as e:
                logger.warning(f"reply_photo failed, sending new message: {e}")
                await update.callback_query.message.reply_text(
                    text=message,
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
        else:
            await update.message.reply_text(
                text=message,
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
    except Exception as e:
        logger.error(f"Error in show_volume_boost_packages: {e}", exc_info=True)
        # Fallback: try to send a new message in chat
        if update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="Sorry, could not show packages. Please try again."
            ) 

async def show_trending_boost_payment(query, package, context):
    """Show custom trending boost payment message after package selection."""
    token_info = context.user_data.get('token_info', {})
    token_name = token_info.get('name', 'Unknown')
    token_address = context.user_data.get('token_address', '')
    solscan_url = f"https://solscan.io/token/{token_address}"
    price = package['price']
    duration = package['duration']
    wallet_address = "54sBoKPai8EWptDfioiANfi9MvZkQq4PXDis89AtYoNX"  # Replace with your actual wallet

    message = (
        f"*{token_name}* ([Solscan]({solscan_url})) Trending Boost is ready to roll 🚀\n\n"
        f"Send *{price} SOL* here:\n\n"
        f"`{wallet_address}`\n\n"
        f"You can pay in parts — share this message to chip in with others!\n\n"
        f"⚠️ You can check this address to track this token. Boosts will start automatically when payment is confirmed."
    )

    keyboard = [
        [InlineKeyboardButton("❓ Need Help?", callback_data="contact_support")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_to_packages")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        await query.edit_message_text(
            text=message,
            reply_markup=reply_markup,
            parse_mode='Markdown',
            disable_web_page_preview=False
        )
    except Exception as e:
        logger.error(f"Error in show_trending_boost_payment: {e}", exc_info=True)
        await query.message.reply_text(
            text=message,
            reply_markup=reply_markup,
            parse_mode='Markdown',
            disable_web_page_preview=False
        ) 